# T-219: Bind automatic acceptance to the verified SHA

Role: developer
Tool: devin
Stage: 9
Depends on: T-218
Independent check: tester
Branch: t-219-sha-bound-acceptance
Worktree: E:/Projects/AgentFlow/worktrees/t-219-sha-bound-acceptance
Resume: none

## Goal

Use the full artifact identity for scheduler and gate decisions. Repair Task File auditing in canonical and legacy worktrees.

## Read first

- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/docs/project-rules.md`
- `.agentsflower/tools/tick.py`
- `.agentsflower/tools/gate.py`
- `.agentsflower/tools/accept.py`

## Allowed files

- `.agentsflower/tools/tick.py`
- `.agentsflower/tools/gate.py`
- `.agentsflower/tools/accept.py`
- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/tests/test_tick.py`
- `.agentsflower/tests/test_endcheck.py`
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

- [ ] A-01: An accepted Tester on a different SHA causes tick to request a fresh review, without trying to accept the current artifact. Only a passing independent review on the exact SHA can allow acceptance.
- [ ] A-02: Gate detects prohibited Task File commits anywhere in the task branch history in either layout, including changes later reverted. The approved change of tasks/_template.md is permitted.
- [ ] A-03: Verify and done evidence is recorded before branch/worktree cleanup. Regression tests exercise the real workflow and preserve existing valid acceptance.
- [ ] A-04: Update VERSION, root version markers, changelog and dated decision as required by project rules. Keep the whole suite green before the commit.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_tick.py`
- `python -m unittest discover -s .agentsflower/tests -p test_endcheck.py`
- `python -m unittest discover -s .agentsflower/tests -p test_accept.py`
- `python -m unittest discover -s .agentsflower/tests -p test_scenarios.py`
- `git diff --check`

## Result
