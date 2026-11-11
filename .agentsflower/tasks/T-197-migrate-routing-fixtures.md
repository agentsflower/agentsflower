# T-197: Migrate legacy routing fixtures to mandatory Jev evidence

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Backup Tool: devin
Backup Model: swe-2-max, effort=max
Routing exception: Human authorized an auditable worker launch on Devin swe-2-high/max on 2026-11-03; this exception authorizes only worker admission and does not weaken mandatory Jev enforcement.
Stage: 8
Depends on: none
Independent check: tester
Branch: t-197-migrate-routing-fixtures
Worktree: E:/Projects/AgentFlow/worktrees/t-197-migrate-routing-fixtures
Resume: none

## Goal

Continue enforcement commit `e011c53` and migrate legacy test fixtures that
still rely on a `Routing exception:` header with no recorded Jev assessment.
Make those fixtures provide valid local assessment evidence or explicitly test
refusal, without weakening the strict admission behavior.

## Read first

- `.agentsflower/tasks/T-194-routing-admission-enforcement.md`
- `.agentsflower/tools/route.py`
- `.agentsflower/tools/run_task.py`
- `.agentsflower/tests/test_run_task.py`
- `.agentsflower/tests/test_scenarios.py`
- `.agentsflower/tests/test_launcher_lifecycle.py`
- `.agentsflower/tests/test_worker_watchdog.py`
- `.agentsflower/tests/test_endcheck.py`

## Allowed files

- `.agentsflower/tests/test_run_task.py`
- `.agentsflower/tests/test_scenarios.py`
- `.agentsflower/tests/test_launcher_lifecycle.py`
- `.agentsflower/tests/test_worker_watchdog.py`
- `.agentsflower/tests/test_endcheck.py`
- `.agentsflower/tests/test_route.py`
- `.agentsflower/tests/test_routing_core.py`
- `.agentsflower/tests/test_routing_scheduler.py`

## Do not touch

- `.agentsflower/tools/route.py`
- `.agentsflower/tools/run_task.py`
- `.agentsflower/tools/tick.py`
- `.agentsflower/tools/dispatch.py`
- `.agentsflower/state/`
- `.agentsflower/tasks/`
- release metadata, external repositories, push, tags, deployment

## Setup

Start from or cherry-pick `e011c53`; preserve the enforcement implementation.

## Port

PORT=8922

## Acceptance criteria

- [ ] C-01: Legacy fixtures no longer rely on exception-only admission when testing a successful launch.
- [ ] C-02: Fixtures that test refusal explicitly provide missing/invalid evidence and assert refusal.
- [ ] C-03: Focused routing/launcher/watchdog tests and the full suite pass.
- [ ] C-04: Enforcement source remains unchanged and the worktree is clean with one successor commit.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_launcher_lifecycle.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_worker_watchdog.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: blocked
Change: 52cb30a on t-197-migrate-routing-fixtures
Files:
- `.agentsflower/tests/test_endcheck.py` - added `route_ok()` (persists a provenance-bearing ok
  assessment bound to a fixture task's requirementsHash) and `MODEL_OPTIONS`; `WorktreeCopyTests.setUp`
  now seeds `docs/model-options.json` plus the T-001 record, so the shared disposable fixture is a
  routed project. This alone also repairs `test_power_guard.py` and `test_worker_watchdog.py` launches.
- `.agentsflower/tests/test_scenarios.py` - `ScenarioFixture.setUp` seeds the same `MODEL_OPTIONS`;
  `make_task` seeds the T-001 record after writing the Task File.
- `.agentsflower/tests/test_run_task.py` - `RoutingAdmissionTests.setUp` drops the inherited seed so
  the class keeps writing every record explicitly; `record()` gains `requestId` provenance; the
  human-exception test rewritten: the note alone refuses (named in the refusal), Jev evidence admits
  with `routingException` recorded and no `overrode`; refusal coverage adds an unprovenanced record;
  T-002 tester launch and the patched `RT_DIR` in-process launch get their own records.
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` -> pass (63 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_launcher_lifecycle.py"` -> pass (8 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_worker_watchdog.py"` -> pass (14 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> fail (641 passed / 1 failed / 4 skipped;
  the one failure is test_approval.py, outside Allowed files - see reason)
- `git diff --check` -> pass (clean)
Criteria:
- C-01: pass - success-launch fixtures now carry valid local Jev evidence bound to the task's
  requirementsHash (test_endcheck.py:63-89,109-111; test_scenarios.py:94-96,154-155;
  test_run_task.py:393,1086,1310-1322); the `Routing exception:` lines that remain are recorded notes
  only (stderr shows "admission stands on Jev evidence").
- C-02: pass - refusal fixtures assert refusal on missing/failed/stale/unprovenanced evidence
  (test_run_task.py:1327-1349) and on the exception line alone (test_run_task.py:1498-1515);
  env-downgrade refusals unchanged (test_run_task.py:1351-1370).
- C-03: partial - all focused routing/launcher/watchdog checks and every suite file except
  test_approval.py pass; the full suite reports 1 failure.
- C-04: pass - `git diff 5cd5ec2 HEAD -- .agentsflower/tools` is empty (enforcement unchanged);
  worktree clean, exactly one successor commit 52cb30a on the cherry-picked e011c53 base.
Question or reason:
- `.agentsflower/tests/test_approval.py` is a legacy exception-only fixture the task's goal text
  describes (`Routing exception: approved fixture task`, no assessment), but it is outside
  `Allowed files`. Under strict admission `tick run --dry-run` now reports the approved task as
  `needs: routing admission` instead of `would: [T-001]`, so
  `test_planned_task_waits_until_approved` fails and C-03's full-suite leg cannot pass without
  editing it (it passed at the pre-enforcement base 1d94e7f; verified). The same one-pattern fix
  applies: write a `codex`-named option into its `docs/model-options.json` and seed a
  `test_endcheck.route_ok(flow, "T-001", task)` record in `ApprovalTests.setUp`. Widen Allowed files
  to include it, or narrow C-03.
Found, not fixed:
- `.agentsflower/tests/test_approval.py` - the one out-of-scope file described above.
- `.agentsflower/tests/test_power_guard.py` - out of scope and unedited; passes transitively via the
  shared `WorktreeCopyTests.setUp` seed.
Proposed memory updates:
- `.agentsflower/state/known-issues.md`: T-194's fixture fallout is wider than launch tests - tick's
  ready-task evaluation consults `route.assessment_problems` too, so dry-run "would launch" fixtures
  (test_approval) also need persisted records. Successor contracts migrating routing fixtures should
  grep for `tick run`/`do_launch` and for `Routing exception:` headers, not only for run_task
  launches.

