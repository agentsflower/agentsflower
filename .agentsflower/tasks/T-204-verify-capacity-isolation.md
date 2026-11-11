# T-204: Verify telemetry chain and capacity-test isolation

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Routing exception: Human authorized an auditable tester launch on Devin swe-2-high/max on 2026-11-03; this authorizes worker admission only and does not replace verification evidence.
Stage: 8
Depends on: none
Verifies: T-203 @ fde6099
Independent check: none - tester task

## Goal

Verify the T-203 telemetry carrier and deterministic capacity-test isolation in
commit `fde6099`.

## Read first

- `.agentsflower/tests/test_studio.py`
- `.agentsflower/tools/route_report.py`
- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_route_report.py`

## Allowed files

- `.agentsflower/tools/route_report.py`
- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_route_report.py`
- `.agentsflower/tests/test_studio.py`
- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/roles/tool-routing.md`
- `GUIDE.md`
- `GUIDE.ru.md`

## Do not touch

- all source files, Task Files, state, branches, and worktrees

## Setup

Verify detached commit `fde6099`; evidence must use exact full paths from
Allowed files only.

## Port

PORT=8928

## Acceptance criteria

- [ ] V-01: Studio and route telemetry focused tests pass with disabled ambient project-model state.
- [ ] V-02: Full unittest suite passes.
- [ ] V-03: Telemetry/docs behavior from T-195 is preserved.
- [ ] V-04: Exact commit is clean and in scope.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_route_report.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git status --short`

## Result

Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (124 passed / 0 failed) - run with ambient .agentsflower/state/project-models.json marking all five probe platforms enabled:false; evidence: .agentsflower/tasks/.runtime/T-204.evidence/T-204.check1_test_studio.txt
- `python -m unittest discover -s .agentsflower/tests -p "test_route_report.py"` -> pass (15 passed / 0 failed); evidence: .agentsflower/tasks/.runtime/T-204.evidence/T-204.check2_test_route_report.txt
- `python -m unittest discover -s .agentsflower/tests` -> pass on verbatim rerun (644 passed / 0 failed, 4 skipped); first verbatim run had 1 intermittent failure in test_run_task.RunTaskTests.test_wall_clock_timeout_kills_the_tree_and_records_an_error (lease not yet released when asserted), which passed in isolated rerun; evidence: .agentsflower/tasks/.runtime/T-204.evidence/T-204.check3_full_suite_rerun.txt and .agentsflower/tasks/.runtime/T-204.evidence/T-204.check3_full_suite.txt
- `git status --short` -> pass (empty output; HEAD = fde60992a4ab5c6a6cf865174bca677fdabc6930); evidence: .agentsflower/tasks/.runtime/T-204.evidence/T-204.check4_commit_scope.txt
Criteria:
- V-01: pass - detached fde6099 checkout, ambient repo-root .agentsflower/state/project-models.json seeded with all five probe platforms (devin, claude, codex, agy, ollama) enabled:false, verified live via studio.load_project_state(REPO_ROOT); both focused runs above passed anyway, so _pin_repo_project_state in .agentsflower/tests/test_studio.py and the StudioApiCase.setUp hook isolate the five capacity probe tests; the seeded file was deleted after the runs, leaving the state dir as found; evidence: .agentsflower/tasks/.runtime/T-204.evidence/T-204.check1_test_studio.txt and .agentsflower/tests/test_studio.py
- V-02: pass - full discover rerun: 644 tests OK, 4 skipped; evidence: .agentsflower/tasks/.runtime/T-204.evidence/T-204.check3_full_suite_rerun.txt
- V-03: pass - route_report.route_telemetry in .agentsflower/tools/route_report.py returns assessments/jevCalls/jevRequestIds/admissions/humanExceptions/jevBypassed (direct probe on an assessment+admission+human-exception history gave {"assessments":1,"jevCalls":1,"jevRequestIds":["req_a"],"admissions":1,"humanExceptions":1,"jevBypassed":false}); .agentsflower/tools/studio.py exposes jev_calls/jev_request_ids/routing_admissions/routing_exceptions/jev_bypassed per task and N/A-honest summary totals; .agentsflower/docs/ai-handoff-protocol.md, .agentsflower/roles/tool-routing.md, GUIDE.md, GUIDE.ru.md all state a "Routing exception" header is an explanatory note only; zero "Routing exception" strings remain in .agentsflower/tools/studio.py or .agentsflower/tools/route_report.py (synthesized Task Files no longer fabricate it); new tests in .agentsflower/tests/test_route_report.py and .agentsflower/tests/test_studio.py pin all of this and pass; evidence: .agentsflower/tasks/.runtime/T-204.evidence/T-204.check2_test_route_report.txt and .agentsflower/tasks/.runtime/T-204.evidence/T-204.check1_test_studio.txt
- V-04: pass - HEAD is exactly fde60992a4ab5c6a6cf865174bca677fdabc6930 detached, git status --short empty, and git show --stat lists only the eight Allowed files (.agentsflower/tools/route_report.py, .agentsflower/tools/studio.py, .agentsflower/tests/test_route_report.py, .agentsflower/tests/test_studio.py, .agentsflower/docs/ai-handoff-protocol.md, .agentsflower/roles/tool-routing.md, GUIDE.md, GUIDE.ru.md); evidence: .agentsflower/tasks/.runtime/T-204.evidence/T-204.check4_commit_scope.txt
New defects (outside the task):
- test_run_task.RunTaskTests.test_wall_clock_timeout_kills_the_tree_and_records_an_error flaked once under the full suite on this Windows host: after the launcher killed the tree on wall-clock timeout, the machine-capacity registry still held the active T-001 lease when the test asserted it empty. Passed standalone (21.8s) and the suite rerun was fully green; the T-203 diff does not touch run_task.py or machine_capacity. Same intermittent Windows test_run_task class already in known-issues; recheck if it starts failing deterministically.
Cannot verify, needs:
- none
Proposed memory updates:
- Add the one-shot test_wall_clock_timeout_kills_the_tree_and_records_an_error lease-release flake above to .agentsflower/state/known-issues.md alongside the existing test_run_task.py Windows flake entries.
