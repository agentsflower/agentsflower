# T-270: Safe snapshot restore (F17b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-269
Independent check: tester
Branch: t-270-safe-snapshot-restore
Worktree: E:/Projects/AgentFlow/worktrees/t-270-safe-snapshot-restore
Resume: none

## Goal

`dashboard/snapshot.py`'s `restore()` must refuse a corrupt/incomplete snapshot BEFORE touching the live dashboard: validate the full asset set first; a mid-restore error must leave either the complete old state or the complete new state - never a mixed version.

## Read first

- `.agentsflower/tools/dashboard/snapshot.py` (`restore`, manifest/asset checks from T-269)
- `.agentsflower/tests/test_dashboard.py` (T-269 snapshot tests)

## Allowed files

- `.agentsflower/tools/dashboard/snapshot.py`
- `.agentsflower/tests/test_dashboard.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] R-01: Corrupt/truncated snapshot restores refuse before any live file is replaced.
- [ ] R-02: An error injected mid-restore leaves old-or-new-complete state (prove via injection).
- [ ] R-03: Valid snapshot restore + skip-missing behavior (T-269) unchanged.
- [ ] R-04: Regression coverage executes nonzero corrupt/error cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
