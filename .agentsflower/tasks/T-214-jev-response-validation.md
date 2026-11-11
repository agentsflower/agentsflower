# T-214: Validate Jev assessment responses

Role: developer
Tool: devin
Stage: 9
Depends on: T-213
Independent check: tester
Branch: t-214-jev-response-validation
Worktree: E:/Projects/AgentFlow/worktrees/t-214-jev-response-validation
Resume: none

## Goal

Validate the response before saving a usable assessment or applying it. Preserve the configured Jev model and existing verified authentication behavior.

## Read first

- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/docs/project-rules.md`
- `.agentsflower/tools/route.py`
- `.agentsflower/tools/plan_route.py`
- `.agentsflower/docs/typesafe.md`

## Allowed files

- `.agentsflower/tools/route.py`
- `.agentsflower/tools/plan_route.py`
- `.agentsflower/docs/typesafe.md`
- `.agentsflower/tests/test_route.py`
- `.agentsflower/tests/test_routing_core.py`
- `.agentsflower/tests/test_plan_route.py`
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

- [ ] A-01: A valid Jev response records finite score, effort, option confidence, and a nonempty request ID separately. Expected scores are 0–2 and confidence/probabilities 0–1.
- [ ] A-02: Missing answers, unknown choices, invalid types or ranges, a missing request ID, or HTTP/network failure produce a persisted failed assessment and a diagnostic. No invalid response can apply a model or pass admission.
- [ ] A-03: Test invalid and successful responses in fixtures without live credentials. An independent live smoke on a synthetic request may confirm the wire contract separately.
- [ ] A-04: Update VERSION, root version markers, changelog and dated decision as required by project rules. Keep the whole suite green before the commit.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_route.py`
- `python -m unittest discover -s .agentsflower/tests -p test_routing_core.py`
- `python -m unittest discover -s .agentsflower/tests -p test_plan_route.py`
- `git diff --check`

## Result
