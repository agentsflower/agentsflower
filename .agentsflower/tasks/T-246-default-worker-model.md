# T-246: Default worker model application (F07a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-246-default-worker-model
Worktree: E:/Projects/AgentFlow/worktrees/t-246-default-worker-model
Resume: none

## Goal

`set_default_worker_model` must apply the configured default to new tasks that declare no explicit model, while an explicit per-task choice is never overridden. The application must respect model admission (a disabled/unsupported default cannot be silently applied).

## Read first

- `.agentsflower/tools/studio.py` (`set_default_worker_model`, task creation)
- `.agentsflower/tools/route.py` (admission reference)
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] M-01: New task without explicit Model gets the configured default.
- [ ] M-02: Task with explicit Model keeps it unchanged.
- [ ] M-03: A disabled/unsupported default is refused visibly rather than silently applied.
- [ ] M-04: Regression coverage executes nonzero default/explicit cases.

## Checks

- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err); ok=r.returncode==0 or (bad and len(bad)<=3 and set(bad) <= {'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing','test_wall_clock_timeout_kills_the_tree_and_records_an_error'}); sys.exit(0 if ok else 1)"`
- `git diff --check`

## Result
Outcome: completed
Change: e0f2e9c on t-246-default-worker-model
Files:
- .agentsflower/tools/studio.py - new resolve_task_worker_model() + _executable_backend(): a task with no explicit Model inherits the configured default_worker_model (tool+model pair, else the devin/swe-2-high floor); an explicit model passes through unchanged. A default on a non-executable backend (unknown platform, catalogue-only provider) or a project-deactivated pick is never applied silently - the nearest activated fallback is substituted and the refusal returned as model_warning (kept pick + warning when nothing qualifies). Wired into register_task_pool and /api/task/create (which now surfaces model_warning). Pool registration no longer crashes on unpriced models: planned_cost_usd stays None and the contract header prints "unknown".
- .agentsflower/tests/test_studio.py - 4 new tests in TestModelQuotaHubIntegration covering default application, explicit preservation, and visible refusal of disabled/unsupported defaults.
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (877 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- M-01: pass - test_register_pool_applies_configured_default_to_model_less_task: model-less payload inherits (ollama, qwen2.5-coder) from docs/model-options.json in the contract header, response and plan.json
- M-02: pass - test_register_pool_keeps_explicit_model_over_default: explicit devin/gpt-5-5-high survives with a different configured default
- M-03: pass - test_register_pool_refuses_disabled_default_visibly (deactivated swe-2-high default -> gpt-5-5-high + warning) and test_register_pool_refuses_unsupported_default_visibly (catalogue-only provider -> fallback + warning; unknown platform with nothing activated -> kept pick + warning)
- M-04: pass - the four tests execute default, explicit and refusal cases end-to-end via /api/task/pool/register
Found, not fixed:
- project_model_fallback.executable() treats any non-provider platform key as executable, so a configured default on an unknown platform is offered back as its own fallback; resolve_task_worker_model detects the identity and reports "no activated fallback" instead of tightening the shared helper (T-248 unifies admission).
- /api/task/create bypasses the ledger/task-file normalization of register_task_pool (no plan.json, no model_warning in the file) - pre-existing shape, only the model resolution was unified.
Proposed memory updates:
- none
