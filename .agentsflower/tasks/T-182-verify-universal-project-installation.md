# T-182: Verify Universal Project Installation & Error Reporting

Role: tester
Tool: devin
Model: swe-2-high
Stage: 7
Depends on: T-181
Branch: t-181-universal-project-installation-git-init
Worktree: E:\Projects\AgentFlow\worktrees\agentsflower-t-181-universal-project-installation-git-init.t-182
Independent check: none
Resume: none
Verifies: T-181

## Context

Independent verification of T-181: universal project installation with auto-git-init for any directory in `install.py` and Studio.

## Goal

Verify that `install.py --git-init` and Studio `/api/project/create` install cleanly into any non-git folder without error, and verify error reporting integrity.

## Read first

- .agentsflower/tasks/T-181-universal-project-installation-git-init.md
- .agentsflower/tools/install.py
- .agentsflower/tools/studio.py
- .agentsflower/studio/studio.js
- .agentsflower/tests/test_install.py
- .agentsflower/tests/test_studio.py

## Allowed files

- nothing

## Do not touch

- all files

## Setup

- none

## Acceptance criteria

- [ ] V-01: `install.py <non-git-dir> --git-init` initializes Git, copies template files, and establishes an initial commit with a valid HEAD.
- [ ] V-02: Studio `/api/project/create` successfully initializes and installs into an uninitialized directory.
- [ ] V-03: `fetchJSON` in `studio.js` correctly exposes JSON error responses from non-200 HTTP calls.
- [ ] V-04: Full test suite passes: `python -m unittest discover -s .agentsflower/tests`.

## Checks

- python -m unittest discover -s .agentsflower/tests -p "test_install.py"
- python -m unittest discover -s .agentsflower/tests -p "test_studio.py"
- python -m unittest discover -s .agentsflower/tests

## Result

<!-- Worker writes outcome below -->
