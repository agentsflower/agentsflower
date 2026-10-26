# T-184: Verify Conductor Chat Tools, Fresh Project Stubs & Dynamic Stages

Role: tester
Tool: devin
Model: swe-2-high
Stage: 7
Depends on: T-183
Branch: t-183-conductor-chat-unblock-tools-fresh-project
Worktree: E:\Projects\AgentFlow\worktrees\agentsflower-t-183-conductor-chat-unblock-tools-fresh-project.t-184
Independent check: none
Resume: none
Verifies: T-183

## Context

Independent verification of T-183: Conductor chat tool unblocking in `studio.py`, `install.py` ledger stub creation, `build.py` fresh project resilience, and dynamic stage filters in Studio.

When recording the Result: put prose first and keep `evidence:` followed only by real repo-relative paths; every file under .agentsflower/tasks/.runtime/<this task>.evidence/ must be named <task id>.<name> (e.g. T-184.checks.txt), never bare filenames, selectors or fragments.

## Goal

Verify that all acceptance criteria of T-183 pass with rigorous checks and unit tests.

## Read first

- .agentsflower/tasks/T-183-conductor-chat-unblock-tools-and-fresh-project-resilience.md
- .agentsflower/tools/studio.py
- .agentsflower/studio/index.html
- .agentsflower/studio/studio.js
- .agentsflower/tools/install.py
- .agentsflower/dashboard/build.py
- .agentsflower/tests/test_studio.py
- .agentsflower/tests/test_install.py

## Allowed files

- nothing

## Do not touch

- all files

## Acceptance criteria

- [ ] V-01: Verify `_build_chat_argv` in `studio.py` sets `--permission-mode dangerous` for devin and allows read tools for claude.
- [ ] V-02: Verify `install.py` installs `state/tasks.md` in clean directories.
- [ ] V-03: Verify `build.py` runs cleanly without uncaught exceptions on freshly initialized empty projects.
- [ ] V-04: Verify `#stageFilters` dynamically renders project stages and has no static phantom stage buttons.
- [ ] V-05: Full test suite passes: `python -m unittest discover -s .agentsflower/tests`.

## Checks

- python -m unittest discover -s .agentsflower/tests -p "test_studio.py"
- python -m unittest discover -s .agentsflower/tests -p "test_install.py"
- python -m unittest discover -s .agentsflower/tests

## Result

<!-- Worker writes outcome below -->
