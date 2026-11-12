# T-233: Idempotent task-pool registration (F01b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-232
Independent check: tester
Branch: t-233-idempotent-pool-registration
Worktree: E:/Projects/AgentFlow/worktrees/t-233-idempotent-pool-registration
Resume: none

## Goal

`register_task_pool` in `studio.py` must be idempotent: re-submitting a byte-identical contract set for the same pool returns the same task IDs and leaves existing Task Files, ledger rows and attempt state untouched - no re-created files, no state reset, no new IDs. Distinguish `identical` at contract-content level (Goals/criteria/checks equal), not just title.

## Read first

- `.agentsflower/tools/studio.py` (`register_task_pool`, ledger save site)
- `.agentsflower/tests/test_studio.py` (T-232 pool tests)

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] R-01: Re-registering the identical contract set returns the same IDs; file contents and
  ledger rows are byte-identical before/after.
- [ ] R-02: Idempotent replay does not reset attempt state, Status, or Result of existing tasks.
- [ ] R-03: Non-identical same-ID contracts still refuse atomically (T-232 behavior preserved).
- [ ] R-04: Regression coverage executes nonzero repeat-registration cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
