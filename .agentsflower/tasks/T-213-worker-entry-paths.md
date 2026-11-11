# T-213: Repair worker entry paths

Role: developer
Tool: devin
Stage: 9
Depends on: T-210
Independent check: tester
Branch: t-213-worker-entry-paths
Worktree: E:/Projects/AgentFlow/worktrees/t-213-worker-entry-paths
Resume: none

## Goal

Resolve worker role and protocol paths against the actual installation and launch working directory. Repair the manual commands and failure guidance that still direct agents to missing files.

## Read first

- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/docs/project-rules.md`
- `.agentsflower/tools/gate.py`
- `.agentsflower/tools/run_task.py`
- `.agentsflower/tools/hooks.py`

## Allowed files

- `.agentsflower/tools/gate.py`
- `.agentsflower/tools/run_task.py`
- `.agentsflower/tools/hooks.py`
- `.agentsflower/tools/cli.py`
- `.agentsflower/commands/`
- `.agentsflower/roles/orchestrator.md`
- `.agentsflower/roles/tool-routing.md`
- `.agentsflower/tasks/_template.md`
- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/docs/project-rules.md`
- `.agentsflower/tests/test_layout.py`
- `.agentsflower/tests/test_scenarios.py`
- `.agentsflower/tests/test_cli.py`
- `.agentsflower/tests/test_hooks.py`
- `GUIDE.md`
- `GUIDE.ru.md`
- `.agentsflower/VERSION`
- `.agentsflower/state/decisions.md`
- `AGENTS.md`
- `CLAUDE.md`
- `CHANGELOG.md`

## Do not touch

- `.agentsflower/state/tasks.md`
- `.agentsflower/docs/project-plan.md`
- Other projects, production, Git remotes, tags, publication and rollout.

## Acceptance criteria

- [ ] A-01: The real gate-generated Developer and Tester instructions identify readable role, protocol and Task File paths from their actual launch directories, including workspace and legacy fixtures.
- [ ] A-02: The normal manual start, update-memory, runbook and handoff commands lead to existing files. Routing recovery prints a working command. CLI usage shows the correct position of --project and the actual launcher filename.
- [ ] A-03: The regression fixture uses .agentsflower, reads the files named in the generated instructions and fails on a missing path. Keep compatibility for a disposable legacy layout.
- [ ] A-04: Update VERSION, root version markers, changelog and dated decision as required by project rules. Keep the whole suite green before the commit.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_layout.py`
- `python -m unittest discover -s .agentsflower/tests -p test_scenarios.py`
- `python -m unittest discover -s .agentsflower/tests -p test_cli.py`
- `git diff --check`

## Result
