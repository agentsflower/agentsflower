# T-212: Guard legacy install entry

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 9
Depends on: none
Independent check: tester
Branch: t-212-guard-legacy-install-entry
Worktree: E:/Projects/AgentFlow/worktrees/t-212-guard-legacy-install-entry
Resume: none

## Goal

Add installer entry checks for two ambiguous inputs, before Git initialization,
project registration, or file writes. This task only prevents unsafe writes.
The legacy migration itself remains in T-210.

## Read first

- `.agentsflower/tools/install.py`
- `.agentsflower/tests/test_install.py`
- `AGENTS.md`

## Allowed files

- `.agentsflower/tools/install.py`
- `.agentsflower/tests/test_install.py`
- `.agentsflower/VERSION`
- `.agentsflower/state/decisions.md`
- `AGENTS.md`
- `CLAUDE.md`
- `CHANGELOG.md`

## Do not touch

- `.agentsflower/tasks/`
- `.agentsflower/state/tasks.md`
- Existing installations, machine registry, remotes, tags and deployment.

## Acceptance criteria

- [ ] G-01: On a fixture containing a valid legacy `.agentflow` installation and no `.agentsflower`, plain install returns nonzero, explains that an update is required, and leaves all files unchanged.
- [ ] G-02: On a fixture containing both layouts, `--update` returns nonzero, names both directories, and leaves all files unchanged. Refusal occurs before Git initialization and project registration, including with `--git-init`.
- [ ] G-03: Ordinary fresh installation and an update of a canonical-only project keep working. Add isolated tests for both refusals and update the version, dated decision, and migration note.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_install.py` - installer regressions and refusal fixtures.
- `git diff --check` - patch hygiene.

## Result
Outcome: completed
Change: f8ba5d6 on t-212-guard-legacy-install-entry
Files:
- .agentsflower/tools/install.py - two entry guards right after the template-self check, before workspace detection, git init, registration and writes: refuse when both `.agentsflower/` and `.agentflow/` hold an installation (names both directories), refuse plain install over a legacy-only `.agentflow/` (points to --update); docstring Safety paragraph updated to match
- .agentsflower/tests/test_install.py - two isolated refusal tests: legacy-only plain install (message, unchanged tree) and both-layouts --update (both names, unchanged tree) including a non-repository target with --git-init (no `.git`, no registry.lock)
- .agentsflower/VERSION - 2.18.0 -> 2.18.1
- AGENTS.md - entry-point version string 2.18.1 (kept in step with install.agents_block())
- CHANGELOG.md - 2.18.1 entry with migration note
- .agentsflower/state/decisions.md - dated 2026-11-11 decision entry
Checks:
- `python -m unittest discover -s .agentsflower/tests -p test_install.py` -> pass (21 passed / 0 failed)
- `git diff --check` -> pass
- `python -m unittest discover -s .agentsflower/tests` -> pass (651 passed / 0 failed, 4 skipped; pre-commit rule from AGENTS.md)
Criteria:
- G-01: pass - test_legacy_only_layout_refuses_plain_install (.agentsflower/tests/test_install.py): legacy `.agentflow/docs/ai-handoff-protocol.md`, no `.agentsflower`, plain install raises SystemExit naming `--update`; file tree before/after identical
- G-02: pass - test_both_layouts_refuse_update_before_git_init_and_registration (.agentsflower/tests/test_install.py): both layouts + --update raises SystemExit naming `.agentsflower` and `.agentflow`, tree unchanged; a non-repository both-layouts target with --git-init is refused before `git init` (no `.git`) and before project registration (no `registry.lock` in the machine state dir); guard sits at install.py before the workspace/git-init block and machine_capacity.register_project
- G-03: pass - existing fresh-install and canonical-update tests unchanged and green (test_install_keeps_project_files_and_adds_blocks, test_second_install_refused_and_update_is_idempotent, test_install_and_update); VERSION 2.18.1, dated decisions.md entry, CHANGELOG migration note
Found, not fixed:
- install.py docstring still says "install AgentFlow" and uses `.agentflow/` in the run examples and several spots; pre-existing rename-era staleness, only the Safety paragraph was touched as the changed behavior
- an update of a legacy-only project still writes into `.agentflow/` in place; the real migration to `.agentsflower/` is T-210 by design
Proposed memory updates:
- none
