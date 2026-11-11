# T-194: Enforce mandatory Jev admission without bypasses

Role: developer
Tool: devin
Model: swe-2-max, effort=max
Backup Tool: devin
Backup Model: swe-2-high, effort=high
Routing exception: Human authorized an auditable worker launch on Devin swe-2-max/high on 2026-11-03; this exception authorizes only this worker admission and must not weaken the product's mandatory Jev enforcement.
Stage: 8
Depends on: none
Independent check: tester
Branch: t-194-routing-admission-enforcement
Worktree: E:/Projects/AgentFlow/worktrees/t-194-routing-admission-enforcement
Resume: none

## Goal

Make missing, malformed, failed, low-confidence, stale, or inadequate Jev assessment evidence refuse task admission before spawn/lease/in-progress, including task-header exceptions, environment overrides, manual mode, dispatch/tick, retries, backups, and fallbacks.

## Read first

- `.agentsflower/tasks/T-189-mandatory-jev-no-bypass.md`
- `.agentsflower/tools/route.py`
- `.agentsflower/tools/run_task.py`
- `.agentsflower/tools/tick.py`
- `.agentsflower/tools/dispatch.py`
- `.agentsflower/tests/test_route.py`
- `.agentsflower/tests/test_routing_core.py`
- `.agentsflower/tests/test_routing_scheduler.py`

## Allowed files

- `.agentsflower/tools/route.py`
- `.agentsflower/tools/run_task.py`
- `.agentsflower/tools/tick.py`
- `.agentsflower/tools/dispatch.py`
- `.agentsflower/tests/test_route.py`
- `.agentsflower/tests/test_routing_core.py`
- `.agentsflower/tests/test_routing_scheduler.py`

## Do not touch

- `.agentsflower/state/`
- `.agentsflower/tasks/`
- `.agentsflower/docs/`
- `.agentsflower/roles/`
- telemetry, release metadata, external repositories, push, tags, deployment

## Setup

nothing

## Port

PORT=8919

## Acceptance criteria

- [ ] C-01: Invalid, missing, stale, low-confidence, or inadequate assessment is refused even with Routing exception.
- [ ] C-02: Direct, manual, automatic, retry, backup, fallback, and environment override paths cannot bypass or downgrade admission.
- [ ] C-03: Valid current assessment with adequate resolved model remains admitted.
- [ ] C-04: Focused routing tests and full suite pass.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_route.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_routing_core.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_routing_scheduler.py"`
- `python -m unittest discover -s .agentsflower/tests`

## Result
Outcome: blocked
Change: e011c53 on t-194-routing-admission-enforcement
Files:
- `.agentsflower/tools/route.py` - strict evidence gate: `_evidence_problems` refuses missing, stale, non-ok, low-band, malformed (no usable `required`) and unprovenanced (no TypeSafe request id) records; `assessment_problems` no longer mints `human-exception` evidence - a `Routing exception:` line is reported as an explanatory note and, only when real Jev evidence admits, rides the evidence as `exception` metadata; `admission` drops the exception override of an inadequate resolved identity; `log_admission` writes `admission` events bound to Jev provenance (the note recorded as `routingException`); `backup_ok` applies the same record checks plus contract staleness when given the parsed task.
- `.agentsflower/tools/run_task.py` - the admission check still runs before attempt creation, ledger `in progress` and worker spawn (also for manual, retry and dispatch-grant launches); the refusal message no longer suggests writing a `Routing exception:` line; a present note is printed as recorded metadata.
- `.agentsflower/tools/tick.py` - `use_backup` passes the parsed task to `route.backup_ok`, binding backup selection to the current contract hash.
- `.agentsflower/tests/test_routing_core.py` - new/updated coverage: exception refused over missing/failed/low-confidence/stale evidence; malformed ok records (no requirement, no request id) refused; contradictory ok+low band refused; env downgrade refused with an exception line; backup staleness; the exception test rewritten to assert the note is recorded, never the source; record fixtures carry request ids.
- `.agentsflower/tests/test_routing_scheduler.py` - the automatic-launch exception test rewritten to assert an actionable need naming the note; an exception line with a valid ok assessment still launches; the no-record backup refusal text updated.
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_route.py"` -> pass (14 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_routing_core.py"` -> pass (30 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_routing_scheduler.py"` -> pass (12 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> fail (570 passed / 64 failed + 4 errors)
Criteria:
- C-01: pass - `assessment_problems` refuses missing/malformed/failed/low-confidence/stale records even with a `Routing exception:` line, and `admission` adds refusal on an inadequate resolved identity (test_routing_core: `test_routing_exception_never_substitutes_for_evidence`, `test_malformed_ok_record_is_refused_not_evidence`, `test_status_ok_with_a_low_band_is_contradictory_and_refused`; test_routing_scheduler: `test_routing_exception_line_cannot_admit_without_evidence`). This task's own history reproduces the fixed hole: four low-confidence assessments were bypassed by a `human-exception` event.
- C-02: pass - every launch funnels through `route.admission` before spawn/lease/`in progress` (direct, `--manual`, retry, dispatch-grant); automatic admission checks `assessment_problems` in `tick.decide`; backups/fallbacks go through `route.backup_ok`, now bound to the contract hash; env-selected weaker identities refuse even with the note (`test_downgrade_with_an_exception_line_is_still_refused`). `dispatch.py` needed no change - it previews `tick` decisions and launches via `run_task`.
- C-03: pass - a current status-ok assessment with adequate resolved identity admits and records `admission` with Jev provenance (`test_ok_assessment_gives_jev_evidence`, `test_admission_checks_the_resolved_identity_after_env`, `test_exception_note_rides_a_valid_admission`, `test_exception_line_does_not_block_a_valid_assessment`).
- C-04: fail - the three focused suites pass; the full suite cannot pass without editing test files outside Allowed files.
Question or reason: Strict admission (C-01/C-02) conflicts with the Allowed files list via C-04: 68 tests in `.agentsflower/tests/test_run_task.py` (53 fail + 2 error), `test_scenarios.py` (4), `test_launcher_lifecycle.py` (5 fail + 2 error) and `test_worker_watchdog.py` (2) launch fixture tasks carrying `Routing exception:` with no recorded assessment - they assert the bypass this task removes (`RoutingAdmissionTests.test_human_exception_admits_and_is_recorded_as_a_human_decision`, and every `RunTaskTests` launch whose shared fixture in `test_endcheck.py`'s `WorktreeCopyTests.setUp` relies on the line). Fixing them means giving those fixtures a recorded assessment (a matching `.route.json` in setup or route.py against a local stand-in) - files outside Allowed files; conversely any admission rule that keeps them green reintroduces the bypass C-01 forbids. Either expand Allowed files to include the fixture test files, or land a fixture-migration task first; the enforcement itself is implemented, committed and focused-green on this branch.
Found, not fixed:
- Installations without `.agentflow/docs/model-options.json` can never produce an `ok` assessment (route.py records `failed`), so under strict admission their tasks can never launch - the exception line was their only path. If Jev-less installs must keep launching, that needs an explicit contract rule; none was invented here because C-01 refuses even a `Routing exception`.
- `dashboard/build.py` and `route_report` still render historical `human-exception` events (correct audit); no new events of that type are produced.

