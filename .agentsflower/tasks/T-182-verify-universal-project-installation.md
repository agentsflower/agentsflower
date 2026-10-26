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
Routing exception: Orchestrator confirmed route devin-swe-2 for independent verification of T-181
Verifies: T-181 @ 3de6a60e1897818884f3517e3bc23ad8b3161a24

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
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"` -> pass (19 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (120 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> pass (627 run / 0 failed / 4 skipped, 417.6s)
Criteria:
- V-01: pass - live install into a true non-git dir (E:\Projects\AgentFlow\tmp-t182-verify\plain, outside every repo): `install.py --git-init` ran `git init -b main`, copied the template (.agentsflower/, AGENTS.md, CLAUDE.md, .claude/commands/, .gitignore), created `chore: initialize AgentsFlower` (HEAD f43f9a6 on main, `git status` clean, 126 tracked files incl. user file app.py). Second live run inside an unrelated repo (%TEMP% under the C:/Users/Win10Pro work tree) created the target's own repo with valid HEAD 29ece3d on main. Without `--git-init` the same dir still stops with "not a git work tree" and stays empty. evidence: .agentsflower/tasks/.runtime/T-182.evidence/live-verification.md
- V-02: pass - live POST /api/project/create {authorized: true} against a real StudioHandler (ephemeral port) on a not-yet-existing dir: HTTP 200 ok, .git + .agentsflower/VERSION present, `git rev-parse --verify HEAD` rc=0 (4bbb2039, branch main). Unit coverage: test_create_with_authorization_initializes_git. evidence: .agentsflower/tasks/.runtime/T-182.evidence/live-verification.md
- V-03: pass - studio.js:204 `if (!res.ok) return await res.json().catch(() => null)` (diff: was throw -> null -> "Unknown error"); live 500 returned {"ok":false,"error":"STOP: ... already holds AgentsFlower; run again with --update"} and live 403 returned {"ok":false,"error":"Explicit human authorization required...","requires_authorization":true}, so res.error now reaches the alert. Authorization modal (studio.js:3293) names `install.py --git-init` and "If this folder is not a Git repository yet, Git will be initialized automatically."
- V-04: pass - full suite 627 tests OK, 4 skipped, at the Verifies commit 3de6a60.
New defects (outside the task):
- Confirmed the developer's "Found, not fixed" note: `install.py <non-repo> --update --git-init` runs `git init` before the "no AgentsFlower to update" refusal, leaving a stray `.git` (verified live; Studio is unaffected, it sends --git-init only on create).
Cannot verify, needs:
- none
Proposed memory updates:
- none (T-181's known-issues proposal already covers the %TEMP%-inside-a-repo caveat; this verification confirmed it firsthand)

