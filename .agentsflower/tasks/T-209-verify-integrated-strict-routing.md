# T-209: Verify integrated strict-routing release carrier

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 8
Depends on: none
Verifies: T-208 @ 890ed89
Independent check: none - tester task
Routing exception: Human authorized an auditable tester launch on Devin swe-2-high/max on 2026-11-03; worker admission only.

## Goal

Independently verify integrated commit `890ed89`, which combines strict Jev
admission and migrated fixtures with the already merged telemetry/capacity
implementation.

## Read first

- `.agentsflower/tools/route.py`
- `.agentsflower/tools/run_task.py`
- `.agentsflower/tools/tick.py`
- `.agentsflower/tests/test_run_task.py`
- `.agentsflower/tests/test_approval.py`
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/tools/route.py`
- `.agentsflower/tools/run_task.py`
- `.agentsflower/tools/tick.py`
- `.agentsflower/tools/dispatch.py`
- `.agentsflower/tests/test_route.py`
- `.agentsflower/tests/test_routing_core.py`
- `.agentsflower/tests/test_routing_scheduler.py`
- `.agentsflower/tests/test_run_task.py`
- `.agentsflower/tests/test_scenarios.py`
- `.agentsflower/tests/test_launcher_lifecycle.py`
- `.agentsflower/tests/test_worker_watchdog.py`
- `.agentsflower/tests/test_endcheck.py`
- `.agentsflower/tests/test_approval.py`

## Do not touch

- all source files, Task Files, state, branches, and worktrees

## Setup

Verify detached commit `890ed89`; evidence must use exact full paths from
Allowed files only.

## Port

PORT=8932

## Acceptance criteria

- [ ] V-01: Focused strict-routing and fixture tests pass.
- [ ] V-02: Full integrated suite passes.
- [ ] V-03: Strict evidence rules hold and Routing exception cannot substitute for Jev evidence.
- [ ] V-04: Exact carrier is clean and in scope.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_route.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_approval.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git status --short`

## Result

Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_route.py"` -> pass (14 passed / 0 failed, exit 0)
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` -> pass (63 passed / 0 failed, exit 0)
- `python -m unittest discover -s .agentsflower/tests -p "test_approval.py"` -> pass (5 passed / 0 failed, exit 0)
- `python -m unittest discover -s .agentsflower/tests` -> pass (649 passed / 0 failed / 4 skipped in 442.550s, exit 0)
- `git status --short` -> pass (clean, no output, exit 0)
Criteria:
- V-01: pass - focused strict-routing and fixture files all green in the detached 890ed89 checkout: the three verbatim focused commands (test_route.py 14, test_run_task.py 63, test_approval.py 5) plus the migrated-fixture files test_routing_core.py 30, test_routing_scheduler.py 12, test_endcheck.py 15, test_scenarios.py 8 (1 skipped), every run exit 0. evidence: .agentsflower/tasks/.runtime/T-209.evidence/T-209.check1_test_route.txt .agentsflower/tasks/.runtime/T-209.evidence/T-209.check2_test_run_task.txt .agentsflower/tasks/.runtime/T-209.evidence/T-209.check3_test_approval.txt .agentsflower/tasks/.runtime/T-209.evidence/T-209.v01_test_routing_core.txt .agentsflower/tasks/.runtime/T-209.evidence/T-209.v01_test_routing_scheduler.txt .agentsflower/tasks/.runtime/T-209.evidence/T-209.v01_test_endcheck.txt .agentsflower/tasks/.runtime/T-209.evidence/T-209.v01_test_scenarios.txt
- V-02: pass - full integrated suite on the carrier: 649 tests, 0 failed, 4 skipped, exit 0; the tree holds both cc9e3f0 telemetry/capacity isolation and the strict-routing chain. evidence: .agentsflower/tasks/.runtime/T-209.evidence/T-209.check4_full_suite.txt
- V-03: pass - strict evidence rules hold: route.py _evidence_problems refuses missing, stale, non-ok, low-confidence, malformed (no usable requirement) and provenance-less (no TypeSafe requestId) records, and backup_ok binds the same staleness check via t=. A 'Routing exception:' header cannot mint evidence: with problems it only adds the 'explanatory note' refusal line; with usable Jev evidence it rides as routingException metadata on an admission event whose source stays jev; the human-exception minting path is deleted (route_report.py only reads historical events). Observed live in the suite log: launches print that the note was recorded while admission stands on Jev evidence, and tests refuse the line alone. evidence: .agentsflower/tools/route.py .agentsflower/tools/run_task.py .agentsflower/tasks/.runtime/T-209.evidence/T-209.v01_test_routing_core.txt .agentsflower/tasks/.runtime/T-209.evidence/T-209.check4_full_suite.txt
- V-04: pass - detached HEAD is exactly 890ed8914ab17bd9174258b97b0fcb2c4b0eb4bc; git status --short and git diff --check clean before and after the suite; the carrier diff vs cbacf41 touches exactly the 9 carried files, all inside the checked task's Allowed files; git diff 25f956b..HEAD over those files is empty, so the strict-routing chain sits tree-identically on current main. evidence: .agentsflower/tasks/.runtime/T-209.evidence/T-209.check5_git_status.txt
New defects (outside the task):
- none
Cannot verify, needs:
- none
Proposed memory updates:
- none