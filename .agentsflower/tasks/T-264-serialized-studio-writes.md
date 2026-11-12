# T-264: Serialized Studio writes (F14b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-263
Independent check: tester
Branch: t-264-serialized-studio-writes
Worktree: E:/Projects/AgentFlow/worktrees/t-264-serialized-studio-writes
Resume: none

## Goal

Project mutations through `studio.py` must be serialized/atomic: concurrent write requests cannot interleave, and a concurrent reader never observes a torn (half-written) state - use a lock or atomic-replace discipline at the write boundary.

## Read first

- `.agentsflower/tools/studio.py` (project write paths, handler threading)
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] S-01: Concurrent write requests serialize (prove via a real 2-writer race test).
- [ ] S-02: A reader mid-write observes only complete states (atomic replace or lock coverage).
- [ ] S-03: Single-request write/read behavior unchanged.
- [ ] S-04: Regression coverage executes nonzero concurrency cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
