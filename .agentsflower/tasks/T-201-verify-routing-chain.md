# T-201: Verify complete strict-routing chain

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 8
Depends on: none
Verifies: T-200 @ 25f956b
Independent check: none - tester task

## Goal

Verify the complete strict-routing implementation and migrated fixtures carried
by T-200 commit `25f956b`.

## Read first

- `.agentsflower/tools/route.py`
- `.agentsflower/tools/run_task.py`
- `.agentsflower/tools/tick.py`
- `.agentsflower/tests/test_approval.py`
- `.agentsflower/tests/test_run_task.py`
- `.agentsflower/tests/test_routing_core.py`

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

Verify detached commit `25f956b`. Result evidence must use exact full paths
from Allowed files only.

## Port

PORT=8926

## Acceptance criteria

- [ ] V-01: Focused routing, launcher, watchdog, and approval tests pass.
- [ ] V-02: Full unittest suite passes.
- [ ] V-03: Routing exception cannot bypass missing/invalid evidence while valid evidence admits.
- [ ] V-04: Exact chain is clean and all changed files are in scope.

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
- `python -m unittest discover -s .agentsflower/tests -p "test_route.py"` -> pass (14 passed / 0 failed in 3.5s, exit 0)
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` -> pass (63 passed / 0 failed in 188.5s, exit 0)
- `python -m unittest discover -s .agentsflower/tests -p "test_approval.py"` -> pass (5 passed / 0 failed in 2.3s, exit 0)
- `python -m unittest discover -s .agentsflower/tests` -> pass (642 passed / 0 failed / 4 skipped in 431.1s, exit 0)
- `git status --short` -> pass (clean, no output, exit 0)
- environment: detached HEAD 25f956befaf9866f4bbcab6bd60de60522e3f552 (= Verifies commit), AGENTFLOW_TARGET=local, PORT=8926
Criteria:
- V-01: pass - focused runs on the detached commit all green: routing test_route.py 14/14, test_routing_core.py 30/30, test_routing_scheduler.py 12/12; launcher test_run_task.py 63/63, test_launcher_lifecycle.py 8/8; watchdog test_worker_watchdog.py 14/14 on rerun; approval test_approval.py 5/5. One transient failure observed on the first focused watchdog run (test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease: "managed processes of the previous worker still run" while its own fake-devin fixture children were still inside their 120s sleep); the same test passed inside the full suite, in an isolated rerun (16.6s) and in the file rerun - the documented Windows orphan-fixture race in known-issues.md, not a defect of the checked chain. evidence: .agentsflower/tests/test_route.py .agentsflower/tests/test_routing_core.py .agentsflower/tests/test_routing_scheduler.py .agentsflower/tests/test_run_task.py .agentsflower/tests/test_launcher_lifecycle.py .agentsflower/tests/test_worker_watchdog.py .agentsflower/tests/test_approval.py
- V-02: pass - "Ran 642 tests in 431.095s / OK (skipped=4)", exit 0 on 25f956b; matches T-200's reported 642/0/4. evidence: .agentsflower/tests/test_scenarios.py
- V-03: pass - code and tests both confirm: route.py _evidence_problems refuses missing, stale, non-ok, low-confidence, malformed (no usable requirement) and unprovenanced records, and when problems exist the 'Routing exception' line only adds the "explanatory note only" problem - there is no human-exception override path left in assessment_problems/admission; on usable Jev evidence the note rides along as evidence["exception"] metadata and run_task.py admits, then prints "admission stands on Jev evidence" (observed live in the test_run_task run for T-001/T-002). Passing tests: test_routing_exception_never_substitutes_for_evidence, test_malformed_ok_record_is_refused_not_evidence, test_ok_assessment_gives_jev_evidence, test_exception_note_rides_a_valid_admission, test_downgrade_with_an_exception_line_is_still_refused, test_stale_contract_makes_the_record_refuse_admission, test_routing_exception_line_cannot_admit_without_evidence, test_exception_line_does_not_block_a_valid_assessment, test_exception_line_is_a_recorded_note_never_admission_evidence (rerun in isolation: ok). evidence: .agentsflower/tools/route.py .agentsflower/tools/run_task.py .agentsflower/tools/tick.py .agentsflower/tests/test_routing_core.py .agentsflower/tests/test_routing_scheduler.py .agentsflower/tests/test_run_task.py
- V-04: pass - `git log --oneline main..HEAD` shows exactly the chain 5cd5ec2 (T-194) -> 52cb30a (T-197) -> 25f956b (T-198) on base 1d94e7f, and `git diff e011c53 5cd5ec2` is empty (tree-identical carry of the original enforcement commit); `git diff --name-only main...HEAD` lists exactly 9 files and every one is inside Allowed files; `git diff --check` and `git status --short` are clean; the branch t-200-accept-routing-fixture-chain resolves to 25f956b. evidence: .agentsflower/tools/route.py .agentsflower/tools/run_task.py .agentsflower/tools/tick.py .agentsflower/tests/test_approval.py .agentsflower/tests/test_endcheck.py .agentsflower/tests/test_routing_core.py .agentsflower/tests/test_routing_scheduler.py .agentsflower/tests/test_run_task.py .agentsflower/tests/test_scenarios.py
New defects (outside the task):
- none new; the transient watchdog failure belongs to the already-documented Windows temp-fixture flake class in .agentsflower/state/known-issues.md (orphaned fixture children still inside their sleep window fail a descendant check); no product defect found.
Cannot verify, needs:
- none
Proposed memory updates:
- none

