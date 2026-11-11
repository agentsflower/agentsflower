# T-221: Repair multi-project discovery and reporting

Role: developer
Tool: devin
Stage: 9
Depends on: T-220
Independent check: tester
Branch: t-221-multi-project-reliability
Worktree: E:/Projects/AgentFlow/worktrees/t-221-multi-project-reliability
Resume: none

## Goal

Use the actual project layout consistently across shared scheduling, metrics, template checks and Studio.

## Read first

- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/docs/project-rules.md`
- `.agentsflower/tools/machine_capacity.py`
- `.agentsflower/tools/dispatch.py`
- `.agentsflower/tools/route_report.py`

## Allowed files

- `.agentsflower/tools/machine_capacity.py`
- `.agentsflower/tools/dispatch.py`
- `.agentsflower/tools/route_report.py`
- `.agentsflower/tools/upstream.py`
- `.agentsflower/tools/studio.py`
- `.agentsflower/tools/conductor.ps1`
- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/tests/test_machine_capacity.py`
- `.agentsflower/tests/test_route_report.py`
- `.agentsflower/tests/test_upstream.py`
- `.agentsflower/tests/test_studio.py`
- `.agentsflower/tests/test_tick.py`
- `.agentsflower/tests/test_conductor.py`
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

- [ ] A-01: Canonical and legacy fixtures are listed and their project limits are enforced. A second Devin slot is refused while devin=1 is occupied. Dispatch preview and aggregate routing reports include both projects.
- [ ] A-02: Template drift reports distinguish clean, changed and check error; a failed check does not emit a drift notification. Use only the approved AgentsFlower template authority.
- [ ] A-03: Studio shows a single entry per discovered repository and preserves Git context. Compare ordinary and parent/code layouts in isolated fixtures.
- [ ] A-04: Update VERSION, root version markers, changelog and dated decision as required by project rules. Keep the whole suite green before the commit.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_machine_capacity.py`
- `python -m unittest discover -s .agentsflower/tests -p test_route_report.py`
- `python -m unittest discover -s .agentsflower/tests -p test_upstream.py`
- `python -m unittest discover -s .agentsflower/tests -p test_studio.py`
- `python -m unittest discover -s .agentsflower/tests -p test_tick.py`
- `python -m unittest discover -s .agentsflower/tests -p test_conductor.py`
- `git diff --check`

## Result
