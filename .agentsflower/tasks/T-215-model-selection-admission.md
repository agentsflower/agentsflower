# T-215: Correct model selection and admission

Role: developer
Tool: devin
Stage: 9
Depends on: T-214
Independent check: tester
Branch: t-215-model-selection-admission
Worktree: E:/Projects/AgentFlow/worktrees/t-215-model-selection-admission
Resume: none

## Goal

Make policy preferences, chosen-option probability and required effort distinct, and enforce the same decision at planning, scheduling and launch.

## Read first

- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/docs/project-rules.md`
- `.agentsflower/tools/route.py`
- `.agentsflower/tools/plan_route.py`
- `.agentsflower/tools/tick.py`

## Allowed files

- `.agentsflower/tools/route.py`
- `.agentsflower/tools/plan_route.py`
- `.agentsflower/tools/tick.py`
- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/roles/tool-routing.md`
- `.agentsflower/docs/typesafe.md`
- `.agentsflower/tests/test_route.py`
- `.agentsflower/tests/test_plan_route.py`
- `.agentsflower/tests/test_routing_core.py`
- `.agentsflower/tests/test_routing_scheduler.py`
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

- [ ] A-01: Among eligible adequate candidates, report both Jev confidence and the probability of the selected candidate. A 1% preferred candidate cannot qualify as a high-confidence automatic choice.
- [ ] A-02: Require explicit recorded confirmation for the medium band, bound to the assessment and current contract. Missing, low or stale evidence is refused. Recheck role, configured availability dates, project rules and the resolved model/effort at admission.
- [ ] A-03: Apply the project effort floor to planning and worker selection. Document the deterministic interaction of complexity caps or configured complexity rules with effort; when no complexity rule is configured report complexity as advisory. A complexity-based decision with inadequate confidence cannot be silently presented as confirmed.
- [ ] A-04: Update VERSION, root version markers, changelog and dated decision as required by project rules. Keep the whole suite green before the commit.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_route.py`
- `python -m unittest discover -s .agentsflower/tests -p test_plan_route.py`
- `python -m unittest discover -s .agentsflower/tests -p test_routing_core.py`
- `python -m unittest discover -s .agentsflower/tests -p test_routing_scheduler.py`
- `git diff --check`

## Result
