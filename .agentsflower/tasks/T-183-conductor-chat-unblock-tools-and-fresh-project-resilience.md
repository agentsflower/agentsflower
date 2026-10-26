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

Outcome: completed
Change: f06988f on t-183-conductor-chat-unblock-tools-fresh-project
Files:
- .agentsflower/tools/studio.py - `_build_chat_argv`: devin `-p` now runs with `--permission-mode dangerous` (tool calls execute instead of being rejected non-interactively); claude gets `--tools Read,Grep,Glob` instead of `--allowedTools ""`
- .agentsflower/tools/install.py - new `state/tasks.md` STUBS entry with the standard ledger table header (created once, never overwritten; also heals `--update` on pre-stub installs)
- .agentsflower/dashboard/build.py - `real_graph` treats a missing, unreadable or headerless ledger as zero rows with a diagnostics warning and a gap note; `_iso_dt` validates `t["created"]` before `fromisoformat` (fallback `t["updated"]`, then now); `route_report.metrics` gets `rows={}` when the ledger is unusable so `ledger.load` cannot `sys.exit` or recreate the file
- .agentsflower/studio/index.html - removed hardcoded Stage 5/6/7 pill buttons from `#stageFilters`
- .agentsflower/studio/studio.js - `renderStageFilters()` renders pills from distinct `state.tasks` stages (only "All Stages" when empty, resets a vanished selection); click handling switched to delegation on `#stageFilters`; called from `loadTasks`
- .agentsflower/tests/test_studio.py - new `test_build_chat_argv_unblocks_cli_tools`; dispatch test now asserts the permission/tools flags end-to-end
- .agentsflower/tests/test_install.py - install test now asserts the ledger stub and its `| ID |` header; dashboard test builds on a fresh 0-task install and again with the ledger deleted
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (121 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"` -> pass (19 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> pass (628 passed / 0 failed, 4 skipped)
Criteria:
- AC-01: pass - `.agentsflower/tools/studio.py` `_build_chat_argv` emits `--permission-mode dangerous` for devin and `--tools Read,Grep,Glob` for claude; evidence: `.agentsflower/tests/test_studio.py` `test_build_chat_argv_unblocks_cli_tools`, `test_chat_dispatches_to_cli_platforms`
- AC-02: pass - `.agentsflower/tools/install.py` `STUBS["state/tasks.md"]` carries the standard `| ID | Title | Stage | ...` header; evidence: `.agentsflower/tests/test_install.py` `test_install_keeps_project_files_and_adds_blocks`
- AC-03: pass - `.agentsflower/dashboard/build.py` runs on a fresh install (0 tasks, ledger present or absent, repo without prior ledger commits) with exit 0; evidence: `.agentsflower/tests/test_install.py` `test_install_delivers_dashboard_assets_and_builds_every_page`
- AC-04: pass - `.agentsflower/studio/index.html` `#stageFilters` holds only the "All Stages" button; `.agentsflower/studio/studio.js` `renderStageFilters` builds pills from stages present in `state.tasks`
- AC-05: pass - `python -m unittest discover -s .agentsflower/tests` -> 628 passed / 0 failed, 4 skipped
Found, not fixed:
- `#newTaskStage` in `index.html` (task-creator form) still offers hardcoded Stage 6/7/8 options - outside AC-04, which covers `#stageFilters` only.
- `--permission-mode dangerous` auto-approves every devin tool call in Conductor chat; that is the flag the CLI itself demanded for non-interactive `-p` runs and is scoped to the Studio chat invocation only.
Proposed memory updates:
- Protocol section "Installing or updating AgentFlow" still says `ledger.py show` creates the ledger; install.py now creates it via STUBS - Orchestrator may align the sentence plus CHANGELOG.md/VERSION/decisions.md per the template-change rule.
