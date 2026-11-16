# Проверка фоновой работы AgentsFlower

Проверено 18.10.2026: Windows 10 Pro 19045, AgentsFlower 2.15.1.
Пути обновлены 15.11.2026 под переименование `.agentflow/` → `.agentsflower/`
(версия 2.18.2). Имена переменных окружения `AGENTFLOW_*` и путь репозитория
`E:\Projects\AgentFlow\code` остаются действующими — это не ребрендинг-ошибка,
а сохранённый namespace совместимости.

1. В PowerShell откройте репозиторий:

   ```powershell
   Set-Location -LiteralPath 'E:\Projects\AgentFlow\code'
   pwsh -NoProfile -File .agentsflower/tools/conductor-panel.ps1 -Status
   ```

   Результат: «Сторож: работает», время последнего круга обновляется.

2. Проверьте работника:

   ```powershell
   python .agentsflower/tools/run_task.py --status
   ```

   У запущенного работника статус `running`. В его JSON в
   `.agentsflower/tasks/.runtime/` записаны `workerTimeout` и `deadline` (UTC).
   Первая строка лога подтверждает `power guard: ES_SYSTEM_REQUIRED held`.

3. После обновления перезапустите сторож, чтобы PowerShell загрузил новый цикл:

   ```powershell
   pwsh -NoProfile -File .agentsflower/tools/conductor-panel.ps1 -Stop
   $env:AGENTFLOW_WORKER_TIMEOUT='1200'
   $env:AGENTFLOW_DEVIN_MODEL_PROBE='on'
   $env:AGENTFLOW_ORCHESTRATORS='devin'
   $env:AGENTFLOW_DEVIN_ARGS='--model swe-2-high'
   $taskScript=(Resolve-Path '.agentsflower/tools/conductor.ps1').Path
   $taskBody='$PSDefaultParameterValues[''Start-Process:WindowStyle'']=''Hidden''; & ''' + $taskScript.Replace("'","''") + ''' -IntervalMinutes 1'
   $taskEncoded=[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($taskBody))
   Start-Process -FilePath (Get-Command pwsh).Source -WindowStyle Hidden -WorkingDirectory (Get-Location).Path -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-EncodedCommand',$taskEncoded
   ```

   Повторите проверку из шага 1: сторож работает, круг обновляется каждую минуту.
   Эти команды используют настроенное окружение AgentsFlower и запускают процесс
   для текущего сеанса Windows. Регистрация автозапуска при входе — отдельная
   настройка; на момент проверки она выключена.

## Ложный «Not logged in» у devin CLI из-под IDE (проверено 17.11.2026)

Шеллы, порождённые внутри IDE (чат-агент, терминал Windsurf/Devin), наследуют
переменные `ACP_BACKEND=windsurf`, `ACP_CLIENT`, `ACP_SESSION_ID`,
`ACP_TOOL_VERSION`, `ACP_AGENT`. С ними `devin` CLI игнорирует
`%APPDATA%\devin\credentials.toml`: `devin auth status` печатает «Not logged in»,
а `run_task.py` падает на pre-flight inference-пробе с отказом модели — при
полностью валидной авторизации.

Симптом → сначала проверить окружение, а не логин:

```bash
env | grep -E '^(ACP_|WINDSURF|CODEIUM)'
env -u ACP_BACKEND -u ACP_CLIENT -u ACP_SESSION_ID -u ACP_TOOL_VERSION -u ACP_AGENT devin auth status
```

или открыть консоль вне IDE — там статус честный.

Правила:

1. **Все** вызовы `devin` / `run_task.py` / `route.py` из IDE-чата — только с
   чистым окружением (та же строка `env -u ...`). Планировщик и кондуктор
   стартуют из Task Scheduler, у них окружение чистое по умолчанию.
2. Не повторять `devin auth login` рефлекторно: если `credentials.toml` свежий
   и clean-env статус показывает логин — браузерный вход ничего не исправит.
3. Если вход реально нужен: `devin auth login` — интерактивный TUI (нужен
   живой терминал; из фонового шелла клавиши не послать — открывать видимое
   окно через `Start-Process`, Enter нажимает человек). Запасной путь —
   `devin auth login --force-manual-token-flow`: URL из окна → браузер → код
   вставляется в то же окно.
4. Гибель воркера и auth-проблема — разные вещи. Прежде чем винить
   авторизацию, смотреть `.agentsflower/tasks/.runtime/T-*.log` и запись
   attempt (у убитого извне воркера `stopReason: environment` / пустой
   exitCode).
