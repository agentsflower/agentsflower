# T-181: Universal Project Installation: Auto Git Init for Any Target Folder in install.py & Studio

Role: developer
Tool: devin
Model: swe-2-high
Stage: 7
Depends on: T-180
Branch: t-181-universal-project-installation-git-init
Worktree: E:\Projects\AgentFlow\worktrees\agentsflower-t-181-universal-project-installation-git-init
Independent check: tester
Resume: none
Routing exception: human authorized universal installation into any folder (2026-10-26)

## Context

When users attempt to install AgentsFlower into a target directory from Studio (or via `install.py`), if the directory is not already a Git repository, the installation currently fails with:
`STOP: <path> is not a git work tree. AgentsFlower tools need git...`
And Studio currently reports `Error initializing: Unknown error` because `fetchJSON` discards the JSON error body on HTTP 500.

The user explicitly requested:
"надо в agentsflower реализовать данный функционал, чтобы было просто и легко делать установку в любую папку"
(Enable simple and effortless installation into any target folder, with automatic Git initialization).

## Goal

1. **`install.py`**:
   - Extend `--git-init` so it works for standalone projects (not just `--workspace`).
   - When `--git-init` is passed (or when installing into a target that is not a git work tree under `--git-init`), automatically run `git init -q -b main <target>`.
   - After copying template files, ensure an initial commit is created (e.g., `git add . && git commit -m "chore: initialize AgentsFlower"`) if the repository has no commits yet (a valid HEAD commit is required for `git worktree` and downstream tools).
2. **`studio.py`**:
   - In `/api/project/create`: pass `--git-init` to `install.py` so any chosen folder can be initialized and installed in one click.
   - Ensure the initial commit is created if the repository is newly initialized.
3. **`studio.js`**:
   - Fix `fetchJSON`: when `!res.ok`, read `await res.json().catch(() => null)` so that `res.error` from the backend is returned and properly shown in UI alerts instead of falling back to `"Unknown error"`.
   - In the "Explicit Authorization Required" modal, display a helpful message:
     "If this folder is not a Git repository yet, Git will be initialized automatically."
4. **Tests**:
   - Add unit tests in `test_install.py` verifying `--git-init` installs cleanly into a non-git directory.
   - Add unit tests in `test_studio.py` verifying `/api/project/create` auto-initializes non-git directories.

## Read first

- .agentsflower/tools/install.py
- .agentsflower/tools/studio.py
- .agentsflower/studio/studio.js
- .agentsflower/tests/test_install.py
- .agentsflower/tests/test_studio.py

## Allowed files

- .agentsflower/tools/install.py
- .agentsflower/tools/studio.py
- .agentsflower/studio/studio.js
- .agentsflower/tests/test_install.py
- .agentsflower/tests/test_studio.py

## Do not touch

- .agentsflower/tools/run_task.py
- .agentsflower/tools/gate.py

## Setup

- none

## Acceptance criteria

- [ ] C-01: `install.py <non-git-dir> --git-init` initializes a new Git repository, installs AgentsFlower files, and creates an initial commit with a valid HEAD.
- [ ] C-02: `POST /api/project/create` in `studio.py` passes `--git-init` and succeeds for non-git directories.
- [ ] C-03: `fetchJSON` in `studio.js` parses and returns JSON error payloads from HTTP 4xx/5xx responses rather than returning null.
- [ ] C-04: Existing tests in `test_install.py` continue to pass without regression.
- [ ] C-05: Unit test suite passes: `python -m unittest discover -s .agentsflower/tests -p "test_install.py" && python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`.

## Checks

- python -m unittest discover -s .agentsflower/tests -p "test_install.py"
- python -m unittest discover -s .agentsflower/tests -p "test_studio.py"

## Result

<!-- Worker writes outcome below -->
