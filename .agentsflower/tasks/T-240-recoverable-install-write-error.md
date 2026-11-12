# T-240: Recoverable install on write error (F04b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-239
Independent check: tester
Branch: t-240-recoverable-install-write-error
Worktree: E:/Projects/AgentFlow/worktrees/t-240-recoverable-install-write-error
Resume: none

## Goal

A filesystem write error during install must leave a recoverable state: re-running install after the error completes without requiring the user to delete files, and partial artifacts from the failed run cannot corrupt the retry.

## Read first

- `.agentsflower/tools/install.py` (write/copy sequence, idempotency)
- `.agentsflower/tests/test_install.py`

## Allowed files

- `.agentsflower/tools/install.py`
- `.agentsflower/tests/test_install.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] R-01: Injected write error mid-install, then plain re-run: install completes cleanly.
- [ ] R-02: Retry needs no manual deletion of installer-owned files.
- [ ] R-03: User-owned pre-existing files are never deleted or clobbered on retry.
- [ ] R-04: Regression coverage executes nonzero error-and-retry cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
