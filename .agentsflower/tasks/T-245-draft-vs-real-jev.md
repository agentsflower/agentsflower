# T-245: Draft vs real Jev assessment (F06c)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-244
Independent check: tester
Branch: t-245-draft-vs-real-jev
Worktree: E:/Projects/AgentFlow/worktrees/t-245-draft-vs-real-jev
Resume: none

## Goal

`synthesize_tasks_from_chat`'s heuristic complexity estimate must never be presented as a confirmed Jev assessment: generated tasks must carry an honest draft/unassessed marker and a real persisted Jev assessment is required before the task can execute.

## Read first

- `.agentsflower/tools/studio.py` (assessment fields on generated tasks)
- `.agentsflower/tools/route.py` (assessment persistence) reference
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] D-01: Generated tasks label heuristic estimates as draft/unassessed - consumers cannot
  mistake them for confirmed Jev assessments.
- [ ] D-02: Launch path still requires a real persisted assessment for the generated task.
- [ ] D-03: Confirmed assessments (when one exists) display unchanged.
- [ ] D-04: Regression coverage executes nonzero draft/real distinction cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
