# T-220: Restore reproducible historical stage checks

Role: developer
Tool: devin
Stage: 9
Depends on: T-219
Independent check: tester
Branch: t-220-historical-stage-revalidation
Worktree: E:/Projects/AgentFlow/worktrees/t-220-historical-stage-revalidation
Resume: none

## Goal

Make historical stage revalidation reproducible without rewriting archived Task Files or previous results. Stage 8 ledger reconciliation is owned by the Orchestrator.

## Read first

- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/docs/project-rules.md`
- `.agentsflower/tools/gate.py`
- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/docs/release-validation.md`

## Allowed files

- `.agentsflower/tools/gate.py`
- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/docs/release-validation.md`
- `.agentsflower/docs/stage-revalidation.md`
- `.agentsflower/tests/test_accept.py`
- `.agentsflower/tests/test_scenarios.py`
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

- [ ] A-01: List the 29 historical Developer contracts with stale path commands and provide a reviewed, explicit equivalent on the current layout. Missing equivalents or failing commands produce a failing stage result; original records and contract history are preserved.
- [ ] A-02: Fixture cases cover unchanged historical commands, explicit equivalents, missing mappings and failed checks. Record exact evidence for Stages 5 and 6; separate genuine new failures from layout drift.
- [ ] A-03: Document how the Orchestrator reconciles Stage 8 plan, statuses, tracked contracts and existing exact-SHA evidence. Any unfinished task remains unfinished until the evidence meets the gate.
- [ ] A-04: Update VERSION, root version markers, changelog and dated decision as required by project rules. Keep the whole suite green before the commit.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_accept.py`
- `python -m unittest discover -s .agentsflower/tests -p test_scenarios.py`
- `git diff --check`

## Result
