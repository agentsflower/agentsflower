# T-217: Repair Windows background launch

Role: developer
Tool: devin
Stage: 9
Depends on: T-216
Independent check: tester
Branch: t-217-windows-background-launch
Worktree: E:/Projects/AgentFlow/worktrees/t-217-windows-background-launch
Resume: none

## Goal

Fix background role setup, scheduling status and preview isolation on Windows. Verify stored scheduled actions on a disposable project.

## Read first

- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/docs/project-rules.md`
- `.agentsflower/tools/conductor.ps1`
- `.agentsflower/tools/conductor-panel.ps1`
- `.agentsflower/tools/tick.py`

## Allowed files

- `.agentsflower/tools/conductor.ps1`
- `.agentsflower/tools/conductor-panel.ps1`
- `.agentsflower/tools/tick.py`
- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/tests/test_conductor.py`
- `.agentsflower/tests/test_tick.py`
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

- [ ] A-01: A logon task points to an existing script in the actual installation. The background prompt gives readable role, protocol and tick paths. A disabled task is shown as disabled.
- [ ] A-02: -Once -DryRun creates no runtime directory, changes no existing state and leaves an unreported completion available for the next real tick.
- [ ] A-03: A real isolated Windows background session can reach TypeSafe and read the expected files. Its tool selection respects the configured restrictions and records why a launch or fallback was refused.
- [ ] A-04: Update VERSION, root version markers, changelog and dated decision as required by project rules. Keep the whole suite green before the commit.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_conductor.py`
- `python -m unittest discover -s .agentsflower/tests -p test_tick.py`
- `git diff --check`

## Result
