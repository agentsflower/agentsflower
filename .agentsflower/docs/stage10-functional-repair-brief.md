# Stage 10 functional repair — approved execution brief

Human approval 2026-11-12. Baseline main@927515cf034a9c8258291915a2a31d8fa1325093, AgentsFlower 2.18.2.

The user approved implementing all 24 findings from the current-chat audit, with the smallest meaningful testable contracts, real complexity assessments, development, independent testing and separate review on DEVIN. This is execution authorization, not a request for another plan-only response. The audit inventoried 378 tracked files and reproduced the material cases on disposable fixtures; syntax validity is not functional proof.

## Routing and resource policy

- Orchestrator and all workers use the Devin platform. Prefer swe-2-high, then swe-2-max when assessed requirements need it. Do not silently substitute other CLIs or Lightning/Flash variants.
- Worker model families for this pool are SWE-2, Argon and Opus under the conditions below. Other catalogue options are not execution authorization for this pool.
- Every executable leaf, Tester and review contract requires a genuine persisted Jev assessment bound to that contract. The Stage 9 human admission exception expired on completion and is NOT authorization for Stage 10.
- If Jev reports Hard (current scale >=1.5), effort above high, or a stronger-model requirement, first decompose further and assess the children. Split independent schema, side-effect, retry and integration behaviors. Do not make meaningless single-line tasks, weaken acceptance, or repeat an unchanged low-confidence request until it passes.
- Low confidence requires clearer context/contract or meaningful decomposition. Use the supported explicit confirmation path for medium confidence.
- Argon is permitted only for an irreducible task; Opus only for an irreducible critical task. Persist the decomposition rationale, real Jev requirement and exact selected model/effort. Their resources are severely limited. Check actual availability/holds, state unknown balance explicitly, and do not spend repeated premium calls chasing a failure. An unresolved resource decision must identify the exact task and minimum use needed.
- Fresh account catalogue lists swe-2-high/max, gemini-4-argon-low/medium/high and claude-opus-5-5-high/xhigh/max. Catalogue presence is NOT remaining quota or inference entitlement; no measured balance was supplied. Recheck before a premium launch.
- Set AGENTFLOW_WORKER_TIMEOUT=0 and AGENTFLOW_TASK_TIMEOUT=0 in this Orchestrator and all child launches. The user explicitly removed task deadlines. Ordinary network/operation timeouts stay separate. Do not introduce a supervisor task-kill deadline.

## Workflow and registration

- Each development artifact gets a fresh independent Tester AND a separate fresh code-review session on the SAME full SHA, all on Devin. Use role tester for a review-only contract because reviewer is not a supported Role value. Require both passing results before acceptance, plus normal gate. Re-review any changed conflict resolution.
- Only workers change product code in isolated worktrees through run_task.py/dispatch.py. The Orchestrator owns contracts and memory. Reuse existing implementations and make scoped changes.
- Keep full-suite-before-commit and release-record requirements. Serialize shared files, including VERSION/CHANGELOG/decisions; do not waive checks for speed or repeat unchanged checks just for presentation.
- No push, tags, publication, deployment or rollout to other product repositories is authorized. After a concrete local candidate exists, ask only for the exact remote action needed for Actions.

The 53 seed units below cover all 24 findings. Allocate unused T-NNN IDs and build a coverage map from finding to leaf, Developer/Test/review and evidence. Further split assessed complex units. Do not combine these into another huge repair contract.

- Diagnose existing T-231 before changing its state: the audit observed an absent recorded process and missing expected log while the ledger still said in progress. Preserve its work/history and reuse its findings for F22c. Do not start a duplicate worker.
- Register and approve the full pool under this human authorization. Tester/review plans can be dependency-blocked until the Developer SHA exists; bind their Verifies and assessment to the actual SHA before launch. Never invent an artifact.
- A leaf has one observable behavior, precise Allowed files, required criteria, a normal-entry regression, a failure/retry case where relevant, and exact executable Checks. Ensure filtered tests actually execute nonzero relevant cases.
- Launch every ready assessed non-overlapping task allowed by actual shared capacity. Keep cycling through implementation, testing, review and acceptance. A registered list alone is not completion.
- Write concise progress to tasks/.runtime/stage10-pool-status.json with coverage map path, counts, launched IDs, blockers, and the Orchestrator session. Counts are status, not completion evidence.

## Seed units

| Unit | Task | Source anchors | Minimum acceptance |
|---|---|---|---|
| F01a | Отказ при конфликте ID | studio.py:register_task_pool | Существующий ID с другим контрактом отклоняется до записи; статус, Result и SHA сохраняются. |
| F01b | Идемпотентная регистрация | studio.py:register_task_pool | Повтор идентичного запроса возвращает прежние IDs и не сбрасывает состояние задачи. |
| F01c | Согласованность пакета | studio.py:register_task_pool | Ошибка в середине пакета и параллельные запросы не оставляют половину пакета, дубли ID или расходящийся ledger. |
| F02a | Исполняемые Checks | studio.py, gate.py:commands | Созданная через API задача после парсинга имеет непустые команды; провальная команда приводит к отказу. |
| F02b | Передача effort | studio.py, gate.py:parse_model | Модель и effort генератора без потери доходят до запуска. |
| F03a | Сохранение старого состояния | install.py | При частичном .agentsflower/state старый журнал и Task Files остаются активными после миграции. |
| F03b | Повтор прерванной миграции | install.py | Конфликтующие данные сохраняются; инъекция ошибки на каждом шаге допускает безопасный повтор без пустого журнала. |
| F04a | MCP preflight до записи | install.py | Битый или чужой конфликтующий MCP config отклоняется до Git init, регистрации и записи AGENTS. |
| F04b | Восстановление установки | install.py | Ошибка записи оставляет восстанавливаемую установку; повтор не требует удаления пользовательских файлов. |
| F05a | Чужие staged-файлы | install.py | Начальный коммит включает только файлы установки, сохраняет прежний индекс и не коммитит посторонний staged-файл. |
| F05b | Git-корень нового проекта | cli.py:cmd_project | Самостоятельный и вложенный режимы выбираются явно; project new не использует родителя случайно. |
| F06a | Полный список требований | studio.py:_extract_discussion_items | Восемь и более требований не обрезаются до шести; каждое связано с задачей. |
| F06b | Область выбранного продукта | studio.py:synthesize_tasks_from_chat | Неизвестные файлы не подменяются tools/studio.py и tests/test_studio.py; неопределённость показывается явно. |
| F06c | Черновик и Jev | studio.py:synthesize_tasks_from_chat | Эвристическая сложность не выдаётся за подтверждённый assessment; перед исполнением нужна реальная оценка. |
| F07a | Модель по умолчанию | studio.py:set_default_worker_model | Default применяется к новой задаче без явной модели с соблюдением допуска; явный выбор сохраняется. |
| F07b | Отключённые модели в чате | studio.py:execute_chat_query | Выключенная платформа или модель отклоняется до внешнего вызова. |
| F07c | Единая политика допуска моделей | route.py, run_task.py, studio.py | Запуск и backup учитывают project flags и поддерживаемый backend одинаково. |
| F08a | Положительное доказательство inference | run_task.py:resource_check | Пустой stdout, echo или help с exit 0 не подтверждает доступ; корректный ответ подтверждает. |
| F08b | Ошибка CLI в Studio | studio.py:execute_chat_query | JSON error с exit 0 даёт ошибку, а не успешное сообщение в истории. |
| F08c | Ответ локального API | local_adapter.py | HTTP 200 с error или неверным completion не даёт ok=True; Ollama/OpenAI-compatible успех разбирается корректно. |
| F09a | Кавычки в аргументах | run_task.py:split_args | Пути и профили с пробелами остаются одним аргументом на Windows/POSIX без shell-интерполяции. |
| F09b | Профиль пробы и исполнителя | run_task.py:resource_check | Параметры аккаунта/профиля, модель и effort пробы совпадают с worker; секреты не логируются. |
| F10a | Верхний JSON-тип Jev | route.py:ask | Ответ [], null, строка и неверный answers дают persisted failed и диагностируемый отказ, без TypeError. |
| F11a | Достоверный статус резерва | failover.py | get_failover_status не объявляет cloud online без проверки; unknown, missing и held различаются. |
| F11b | Единый выбор резерва | failover.py, route.py, tick.py | Статическая отдельная таблица заменена общим routing; неподдерживаемый local backend не предлагается как worker. |
| F11c | Реальный перенос контекста | failover.py, run_task.py | Сообщение о переключении следует за действительным поддерживаемым переходом с сохранённым контекстом. |
| F12a | Цель Graft impact | graft.py:graft_impact | Два разных файла передаются как разные цели, результат относится к указанному файлу. |
| F12b | Graft в preflight | gate.py:graft_blast_radius | Функция подключена к предусмотренной проверке, а не остаётся недостижимой после main. |
| F12c | Статус Graft-анализа | graft.py, studio.py | Отсутствие или ошибка графа отличается от достоверно пустого blast radius; fallback обозначен. |
| F13a | Доступные действия Studio | studio/index.html, studio/studio.js | Кнопка синтеза и поиск доступны; реальные клики доходят до нужных API. |
| F13b | Осиротевшие DOM-привязки | studio/studio.js | Неиспользуемые обработчики удалены или привязаны к реальным элементам; поддерживаемые действия проходят smoke. |
| F14a | Отзывчивость HTTP | studio.py:run_studio | Длительный чат, Graft или build не блокирует GET статуса и навигацию. |
| F14b | Параллельные записи Studio | studio.py | Мутации проекта сериализуются или атомарны; параллельный читатель не видит повреждённое состояние. |
| F15a | Origin и Host API | studio.py:StudioHandler | Штатный UI работает; посторонний источник отклоняется до изменений; CORS не разрешает любой источник. |
| F15b | Границы выбранного проекта | studio.py:StudioHandler | GET и POST одинаково ограничены зарегистрированными проектами и не открывают чужие файлы. |
| F16a | Неизвестная цена | plan_route.py:lookup_model_pricing | Нет произвольного тарифа 2.5 и автоматической бесплатности SWE; цена имеет источник или unknown. |
| F16b | Оценочные и реальные расходы | studio.py analytics, dashboard/build.py | Оценки отделены от измерений; отсутствующие значения остаются N/A. |
| F17a | Полный снимок dashboard | dashboard/snapshot.py | Снимок включает index, graph, roadmap и согласованные шаблоны/CSS/JS. |
| F17b | Восстановление снимка | dashboard/snapshot.py | Повреждённый снимок отказывается до замен; ошибка не оставляет смешанную версию. |
| F18a | MV3 CSP по токенам | skills/chrome-extension-mv3/scripts/mv3_lint.py | Допустимые wasm-unsafe-eval и connect-src https проходят, запрещённый script-src отклоняется по Chrome docs. |
| F19a | Содержательная проверка JSON-LD | skills/geo-seo-audit/scripts/geo_audit.py | Пустой объект не получает максимум; массивы и @graph поддержаны; рейтинг обозначен как эвристика. |
| F20a | Реальный безлимитный режим | run_task.py, launch configuration | Для пула WORKER_TIMEOUT=0 и TASK_TIMEOUT=0 дают deadline=null, старые 2400 секунд не наследуются скрыто. |
| F20b | Исчезнувший исполнитель | run_task.py, tick.py, dashboard | Пропавший или переиспользованный PID не выглядит running; состояние, leases и восстановление согласованы. |
| F21a | Ревью итогового SHA | gate.py, accept.py | Pass старого SHA не сертифицирует изменения разрешённого merge-конфликта; требуется новая независимая проверка. |
| F21b | Проверка итогового релиза | review contracts, release validation | Свежие Tester и review проверяют полный итоговый артефакт; локальная проверка и remote CI различаются. |
| F22a | Версия и MCP документация | README.md, GUIDE.md, GUIDE.ru.md | Badge, примеры, реальные имена и mutability MCP соответствуют коду. |
| F22b | Однозначная текущая память | state/current-step.md, state/handoff.md | Текущие указания и роли непротиворечивы; старые события сохраняются как история. |
| F22c | Активные legacy-ссылки | roles, commands, docs, runbook | Исправлены нерабочие активные ссылки, сохранены исторические записи и рабочая совместимость; использовать материалы T-231. |
| F23a | Неиспользуемый код | local_adapter.py, failover.py, UI | Удалить подтверждённо лишние check_port, импорты, переменные и повторные пробы после проверки потребителей. |
| F23b | Завершение исключения Stage 9 | runtime maintenance, project-rules.md | Временный stage9-human-launch.py не действует после завершения Stage 9; разрешение закрыто, audit records сохранены. |
| F23c | Очистка завершённых артефактов | worktree and runtime inventory | Каждое удаление имеет владельца, сохранённый коммит и принятую замену; активные задачи и доказательства сохранены. |
| F24a | Сквозные пользовательские проверки | tests, Studio, CLI, MCP | Цепочка Studio->Task File->Jev->worker->Tester->review->gate, retry/migration/recovery проверена обычными входами. |
| F24b | Remote CI конкретного кандидата | .github/workflows/ci.yml | После локальной готовности запросить точный push/ref; реально пройти матрицу, не объявляя локальный pass удалённым. |

## Final evidence

Keep compatibility fixtures and historical Task Files. Every original finding must map to accepted tested changes or an explicit unresolved item and reason. Verify actual public entry points; do not satisfy functional criteria only by changing prose or asserting internal constants.
