# T-241: Foreign staged files excluded from initial commit (F05a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-241-foreign-staged-files-excluded
Worktree: E:/Projects/AgentFlow/worktrees/t-241-foreign-staged-files-excluded
Resume: none

## Goal

The planned initial commit in `install.py` must contain only the files the install itself placed: pre-staged foreign files in the target index must stay staged-but-uncommitted (or otherwise untouched), never swept into the installer's first commit.

## Read first

- `.agentsflower/tools/install.py` (git add/commit planning near `rev-parse --verify HEAD`)
- `.agentsflower/tests/test_install.py`

## Allowed files

- `.agentsflower/tools/install.py`
- `.agentsflower/tests/test_install.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] F-01: With foreign files staged before install, the initial commit's file list contains
  only install-owned files.
- [ ] F-02: The foreign files' staged state and contents are preserved after install.
- [ ] F-03: No-repo/empty-index initial commit behavior unchanged.
- [ ] F-04: Regression coverage executes nonzero foreign-staged cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
