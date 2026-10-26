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
Outcome: completed
Change: 3de6a60 on t-181-universal-project-installation-git-init
Files:
- .agentsflower/tools/install.py - `--git-init` without `--workspace` runs `git init -q -b main` whenever the target is not the root of a repository of its own (no work tree, or a subfolder of an unrelated repo); after the files are written an initial `chore: initialize AgentsFlower` commit is created when the repo has no HEAD (fallback `-c` identity only when user.name/user.email are unset); docstring and `--git-init` help updated.
- .agentsflower/tools/studio.py - `/api/project/create` appends `--git-init` to the install.py command (create only, not update, so a refused update leaves no stray `.git`).
- .agentsflower/studio/studio.js - `fetchJSON` returns the parsed JSON error body on `!res.ok` (`.catch(() => null)` fallback), so `res.error` reaches UI alerts; the authorization modal names `install.py --git-init` and adds "If this folder is not a Git repository yet, Git will be initialized automatically." on the install path.
- .agentsflower/tests/test_install.py - new tests: `--git-init` install into a plain folder (repo, files, initial commit, HEAD on main), dry-run writes nothing, existing repo untouched; `test_install_and_update` drops its now-redundant manual commit (the installer's initial commit covers it).
- .agentsflower/tests/test_studio.py - `_unattach` helper; new tests: authorized create on a non-git dir yields ok + `.git` + valid HEAD; authorized update on a non-git dir is refused without creating `.git`.
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"` -> pass (19 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (120 passed / 0 failed)
Criteria:
- C-01: pass - .agentsflower/tools/install.py (git-init branch at the rev-parse check, HEAD-commit block before `return plan`); covered by test_git_init_installs_into_a_plain_folder in .agentsflower/tests/test_install.py
- C-02: pass - .agentsflower/tools/studio.py do_POST create/update block; covered by test_create_with_authorization_initializes_git in .agentsflower/tests/test_studio.py
- C-03: pass - .agentsflower/studio/studio.js fetchJSON
- C-04: pass - test_install.py ran 19/19 OK including all pre-existing tests; full suite 627 tests OK (4 skipped) run before the commit
- C-05: pass - both commands above exit 0 in the worktree
Found, not fixed:
- `install.py <non-repo> --update --git-init` still runs git init before the "no AgentsFlower to update" refusal, leaving a `.git` (pre-existing shape shared with `--workspace --git-init`; Studio avoids it by sending `--git-init` only on create).
Proposed memory updates:
- known-issues.md: `C:/Users/Win10Pro` is itself a git work tree on this machine, so tempfile-based "non-git" fixtures actually exercise the inside-another-repository path; `--git-init` handles it by creating the target's own repo, which is why C-01 also covers that case.
