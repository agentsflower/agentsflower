# T-199: Verify approval fixture migration

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 8
Depends on: none
Verifies: T-198 @ 25f956b
Independent check: none - tester task

## Goal

Independently verify the exact T-198 fixture-only commit and ensure strict
Jev admission remains green across the full suite.

## Read first

- `.agentsflower/tests/test_approval.py`
- `.agentsflower/tests/test_endcheck.py`
- `.agentsflower/tools/route.py`
- `.agentsflower/tools/tick.py`

## Allowed files

- `.agentsflower/tests/test_approval.py`
- `.agentsflower/tests/test_endcheck.py`
- `.agentsflower/tools/route.py`
- `.agentsflower/tools/tick.py`

## Do not touch

- all source files, Task Files, state, branches, and worktrees

## Setup

Verify detached commit `25f956b`. Result evidence must use exact full paths
from Allowed files only.

## Port

PORT=8924

## Acceptance criteria

- [ ] V-01: Approval-focused test passes with a routed local fixture.
- [ ] V-02: Full unittest suite passes.
- [ ] V-03: Exact commit is clean and no enforcement source changed.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_approval.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git status --short`

## Result

Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_approval.py"` -> pass (5 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> pass (642 passed / 0 failed / 4 skipped)
- `git status --short` -> pass (empty output, exit 0, before and after the suite)
Criteria:
- V-01: pass - ApprovalTests runs 5/5 green on a routed local fixture (setUp seeds a docs/model-options.json catalog with a codex-named default-model option plus a provenance-bearing ok assessment bound to the fixture requirementsHash via test_endcheck.route_ok, so the tick dry-run admits the task through local Jev evidence, not the exception note) - evidence: .agentsflower/tests/test_approval.py
- V-02: pass - full suite "Ran 642 tests in 440.443s / OK (skipped=4)", no failures and no errors - evidence: .agentsflower/tests/test_approval.py
- V-03: pass - detached HEAD is exactly 25f956befaf9866f4bbcab6bd60de60522e3f552, status clean before and after the suite, the commit changes one test file only (+9) and leaves tools and state untouched vs its parent - evidence: .agentsflower/tests/test_approval.py
New defects (outside the task):
- none
Cannot verify, needs:
- nothing; check outputs saved in the attempt evidence folder as T-199.check1_approval.txt,
  T-199.check2_full_suite.txt, T-199.check3_git_status.txt
Proposed memory updates:
- none

