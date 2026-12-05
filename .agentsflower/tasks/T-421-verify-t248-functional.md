# T-421: Verify unified model admission (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-248
Independent check: none
Branch: t-421-verify-t248-functional
Worktree: E:/Projects/AgentFlow/worktrees/t-421-verify-t248-functional
Resume: none
Verifies: T-248 @ 2c8904f6933439bc72b7d1fe7d8dbe4f1cab132d

## Goal

Independently verify T-248 artifact 2c8904f6933439bc72b7d1fe7d8dbe4f1cab132d: ONE admission check governs launch, routing selection, Jev backup, and chat - a model refused at any entry is refused at all entries under identical project flags; deactivated/unsupported picks are filtered before selection; allowed models still work. Drive real cross-entry parity cases in a checkout of 2c8904f6933439bc72b7d1fe7d8dbe4f1cab132d with your own driver - do not just re-run the developer tests.

## Read first

- `.agentsflower/tasks/T-248-unified-model-admission.md` (contract under test, Result at 2c8904f6933439bc72b7d1fe7d8dbe4f1cab132d)
- `.agentsflower/tools/route.py` (project_model_admission, eligibility, admission, backup_ok)
- `.agentsflower/tools/studio.py` (execute_chat_query admission)
- `.agentsflower/tools/run_task.py` (launch gate)

## Allowed files

- `.agentsflower/tasks/.runtime/T-421.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_route.py"` (in a checkout of 2c8904f6933439bc72b7d1fe7d8dbe4f1cab132d)

## Acceptance criteria

- V-01: [functional] identical verdicts across entries: for at least deactivated-platform, deactivated-model, unsupported-backend and allowed-model cases, launch admission, routing selection, backup_ok and chat all refuse/admit identically under the same project flags - independently reproduce with your own driver
- V-02: [functional] a deactivated resolved model can neither be selected nor serve as the Jev backup; allowed picks proceed
- V-03: [functional] chat refusal for a deactivated model returns the same refusal the shared check produces (no divergent policy)
- V-04: [functional] suite passes at 2c8904f6933439bc72b7d1fe7d8dbe4f1cab132d; record pass/fail counts

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_route.py"` -> pass (27 passed / 0 failed), run in the detached checkout of 2c8904f6933439bc72b7d1fe7d8dbe4f1cab132d
- extra: `python -m unittest discover -s .agentsflower/tests` -> pass (892 passed / 0 failed, 6 skipped), matching the developer's claimed counts at this SHA
- own driver (not the developer tests): `.agentsflower/tasks/.runtime/T-421.evidence/T-421.t421a2_parity_driver.py` builds a temp project (tools copied from the checked commit, own model-options catalogue incl. a tool-named `devin` option declaring CLI default `swe-default`, own fake TypeSafe HTTP endpoint, stubbed local_adapter/CLI exec) and drives five real entries - launch `route.admission`, manual-style launch, routing `route.py <tid>` subprocess, `route.backup_ok` (tick.py's call shape), Studio chat `studio.execute_chat_query` - against one shared `state/project-models.json`; full per-entry output in `T-421.t421a2-parity-report.json` and `T-421.run3.log`
Criteria:
- V-01: pass - under identical flags every entry agrees. Deactivated platform (devin): shared/launch/backup/chat all refuse `platform 'devin' is deactivated for this project` (launch/backup prefix it `the project admission policy refuses ...`); routing excludes all devin options before Jev (`excluded[dvn-mid]`, offered=[cdx-main, cld-main], choice=cdx-main). Deactivated model (devin/swe-2-high): same four-way refusal with `model 'swe-2-high' on 'devin' is deactivated for this project`; Jev named dvn-mid but the resolved-identity filter held it before selection (`adequateHeld`). Unsupported backend (openrouter): shared/launch/backup all refuse `platform 'openrouter' has no executable backend` (backup reaches the shared check in my catalogue since prv-net resolves); chat refuses at its earlier tool whitelist (400 `Unsupported chat tool`) - stricter, not divergent; routing excludes prv-net with the shared reason. Allowed model: all entries admit; routing selects dvn-mid with cdx-main backup; chat 200. evidence: .agentsflower/tasks/.runtime/T-421.evidence/T-421.t421a2-parity-report.json .agentsflower/tasks/.runtime/T-421.evidence/T-421.t421a2_parity_driver.py .agentsflower/tasks/.runtime/T-421.evidence/T-421.run3.log
- V-02: pass - case-B record: Jev named dvn-mid yet `choice=devin` (resolves swe-default, an allowed pick - selection rotated inside the platform to a permitted identity), `backupChoice=cdx-main`, and `adequateHeld` carries both swe-2-high options with the deactivated reason; `backup_ok(devin, swe-2-high)` refuses under the same flags. A deactivated resolved model can neither be selected nor serve as the Jev backup; flag-clean picks proceed (case D, case E2).
- V-03: pass - `execute_chat_query` returns the shared check's reason string verbatim: `platform 'devin' is deactivated for this project`, `model 'swe-2-high' on 'devin' is deactivated for this project`, resolved-default `model 'swe-default' on 'devin' is deactivated for this project`, and ollama post-gate pick `model 'qwen-coder-7b' on 'ollama' is deactivated for this project` - all string-equal to `route.project_model_admission` output (studio.py:3964-3973, 3994-3998, 4048-4054 pass `err` through to the 403 response). The 2c8904f additions bind the resolved identity too: empty-Model launch and chat resolve `swe-default` via cli_default_model and are refused identically, including the manual-style launch; the ollama auto-pick is rechecked after the gate and refused before execution.
- V-04: pass - `test_route.py` 27 passed / 0 failed; full suite 892 passed / 0 failed / 6 skipped at the verified commit; checkout left clean at 2c8904f6933439bc72b7d1fe7d8dbe4f1cab132d.
New defects (outside the task):
- none in product code. Process note: the Result this Task File carried at attempt-2 launch was attempt 1's text with the SHA rewritten to 2c8904f, though attempt 1's evidence was measured on 7f8f16c (its own log and baseline show so); this Result is measured on 2c8904f and supersedes it. Confirmed unchanged, already disclosed: `route.shared_failover_candidates` stays advisory-only and does not apply project flags (route.py:341-346); its failover.py consumer is outside this contract's named entries.
Cannot verify, needs:
- nothing.
Proposed memory updates:
- none.
