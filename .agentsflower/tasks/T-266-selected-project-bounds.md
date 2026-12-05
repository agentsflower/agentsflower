# T-266: Selected-project bounds (F15b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-346
Independent check: tester
Branch: t-266-selected-project-bounds
Worktree: E:/Projects/AgentFlow/worktrees/t-266-selected-project-bounds
Resume: none

## Goal

`StudioHandler` must bound GET and POST equally to registered/selected projects: any endpoint currently readable cross-project must refuse foreign-project access with the same strictness as mutations - no reads of foreign project files.

## Read first

- `.agentsflower/tools/studio.py` (`StudioHandler` do_GET/do_POST project scoping)
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] B-01: GET endpoints refuse paths/projects outside the selected set (enumerate each
  checked endpoint).
- [ ] B-02: POST refuses foreign targets equally (parity with GET rules).
- [ ] B-03: Selected-project reads/writes work unchanged.
- [ ] B-04: Regression coverage executes nonzero foreign-access cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
