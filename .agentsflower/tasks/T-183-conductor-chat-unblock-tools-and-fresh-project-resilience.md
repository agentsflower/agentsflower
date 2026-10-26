# T-183: Unblock Conductor Chat Tools, Session Resumption, Fresh Project Stubs & Dynamic Stages

Role: developer
Tool: devin
Model: swe-2-high
Stage: 7
Depends on: T-181
Branch: t-183-conductor-chat-unblock-tools-fresh-project
Worktree: E:\Projects\AgentFlow\worktrees\agentsflower-t-183-conductor-chat-unblock-tools-fresh-project
Independent check: tester
Resume: none
Routing exception: Orchestrator confirmed route devin-swe-2 for T-183

## Context

In Studio Conductor chat (`/api/chat`):
1. Devin in non-interactive mode (`-p`) was invoked with `--permission-mode auto` in `studio.py:3389`. Devin CLI rejected all tool calls requiring confirmation with: `warning: rejected a tool call that requires confirmation. Running in non-interactive mode. Use --permission-mode dangerous to auto-approve all tools.`
2. Claude was invoked with `--allowedTools ""` in `studio.py:3394`, depriving it of any tools to read project files.
3. In fresh/empty projects, clicking "Rebuild Analytics" failed with `FileNotFoundError: state/tasks.md` because `state/tasks.md` was missing from `STUBS` in `install.py`, and `build.py` had no fallback for missing ledger or uncommitted repos.
4. Studio Kanban displayed hardcoded phantom stages (`Stage 5`, `Stage 6`, `Stage 7`) in `index.html` even when a project was empty or had different stages.

## Goal

1. Unblock CLI tools for Conductor chat in `studio.py`:
   - Devin: use `--permission-mode dangerous` in non-interactive `-p` invocation so tool calls (Read, Grep, etc.) are executed instead of rejected.
   - Claude: allow safe read tools `--tools Read,Grep,Glob` instead of `--allowedTools ""`.
2. Add `state/tasks.md` stub to `STUBS` in `install.py` with standard ledger markdown table header.
3. Harden `build.py`:
   - Handle missing `LEDGER` gracefully without throwing `FileNotFoundError`.
   - Validate `t["created"]` before `datetime.fromisoformat()` with fallback to current date or `upd` if malformed.
4. Remove static hardcoded stage buttons (`Stage 5, 6, 7`) from `index.html`, dynamically populate `#stageFilters` in `studio.js` based on `state.tasks`, and hide or show only "All Stages" when 0 tasks exist.
5. Add unit tests for the chat argv builders, the fresh repo install stub, and build.py empty repo handling.

## Read first

- .agentsflower/tools/studio.py
- .agentsflower/studio/index.html
- .agentsflower/studio/studio.js
- .agentsflower/tools/install.py
- .agentsflower/dashboard/build.py
- .agentsflower/tests/test_studio.py
- .agentsflower/tests/test_install.py

## Allowed files

- .agentsflower/tools/studio.py
- .agentsflower/studio/index.html
- .agentsflower/studio/studio.js
- .agentsflower/tools/install.py
- .agentsflower/dashboard/build.py
- .agentsflower/tests/test_studio.py
- .agentsflower/tests/test_install.py

## Do not touch

- all other files

## Acceptance criteria

- [ ] AC-01: `_build_chat_argv` in `studio.py` passes `--permission-mode dangerous` for `devin` and safe read tools for `claude`.
- [ ] AC-02: `install.py` creates `state/tasks.md` from `STUBS` on initial installation.
- [ ] AC-03: `build.py` runs cleanly on an empty project (0 tasks, freshly initialized) without throwing exceptions.
- [ ] AC-04: `#stageFilters` in `index.html` contains no hardcoded stages, and `studio.js` dynamically renders stages present in `state.tasks`.
- [ ] AC-05: Full test suite passes: `python -m unittest discover -s .agentsflower/tests`.

## Checks

- python -m unittest discover -s .agentsflower/tests -p "test_studio.py"
- python -m unittest discover -s .agentsflower/tests -p "test_install.py"
- python -m unittest discover -s .agentsflower/tests

## Result

<!-- Worker writes outcome below -->
