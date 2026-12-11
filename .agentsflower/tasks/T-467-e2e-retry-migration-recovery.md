# T-467: Operational-path evidence audit and gaps (F24a operations, decomposed from T-283)

Role: developer
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-282, T-266
Independent check: tester
Branch: t-467-e2e-retry-migration-recovery
Worktree: E:/Projects/AgentFlow/worktrees/t-467-e2e-retry-migration-recovery
Resume: none

## Goal

Close the operational end-to-end evidence gap without duplicating accepted coverage: inventory the existing retry, migration and recovery proofs, execute the relevant public-entry scenarios, and add only missing discriminating regression coverage in a new operations-focused test file. Defects found become precise seed proposals in the Result, not silent patches.

## Read first

- `.agentsflower/tests/test_scenarios.py` (quota recovery, interrupted merge, open-task migration, interrupted migration)
- `.agentsflower/tests/test_run_task.py`, `.agentsflower/tests/test_tick.py`, `.agentsflower/tests/test_worker_watchdog.py` (retry/dead-attempt/recovery coverage)
- `.agentsflower/tests/test_install.py` (migration fixture style)
- `.agentsflower/tools/run_task.py`, `.agentsflower/tools/tick.py`, `.agentsflower/tools/install.py` (public entries)
- `.agentsflower/docs/stage10-functional-repair-brief.md` (F24a)

## Allowed files

- `.agentsflower/tests/test_e2e_operations.py`

## Do not touch

- Product code, other test files, state files, ledger rows, remotes, pushes, deployment.
- `CHANGELOG.md`, `.agentsflower/VERSION`, `.agentsflower/state/decisions.md` - Stage-10 release bookkeeping is centralized in T-376.

## Port

PORT=8934

## Acceptance criteria

- [ ] O-01: The Result maps each required operational flow (retry, migration, recovery) to the exact pre-existing tests that already prove it through public entries, and names any remaining gap precisely.
- [ ] O-02: Retry evidence is executed or added for a controlled worker failure/stop followed by a normal retry path; attempt history and preserved artifacts are asserted.
- [ ] O-03: Migration evidence is executed or added for a disposable project with open tasks; ledger state, Task Files and project-owned memory survive as required.
- [ ] O-04: Recovery evidence is executed or added for dead/vanished/uncertain worker state; process state, lease visibility and ledger/need reporting stay consistent.
- [ ] O-05: `.agentsflower/tests/test_e2e_operations.py` contains only discriminating missing-link coverage (no copy-paste duplication of already accepted tests), executes nonzero cases, and every defect or unproven boundary is reported with a proposed seed.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_e2e_operations.py` - O-02, O-03, O-04, O-05
- `python -m unittest discover -s .agentsflower/tests` - O-01, O-05
- `git diff --check` - hygiene

## Result
