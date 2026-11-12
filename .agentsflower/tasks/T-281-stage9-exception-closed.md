# T-281: Stage-9 exception closed (F23b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-280
Independent check: tester
Branch: t-281-stage9-exception-closed
Worktree: E:/Projects/AgentFlow/worktrees/t-281-stage9-exception-closed
Resume: none

## Goal

The Stage 9 human launch exception must be provably inert post-Stage-9: `stage9-human-launch.py` (or its current equivalent) refuses or no-ops outside its retired window, the project-rules provision is marked closed with its audit records preserved - history kept, mechanism dead.

## Read first

- `.agentsflower/tools/` (stage9 exception launcher name in runtime)
- `.agentsflower/docs/project-rules.md` (exception provision)
- `.agentsflower/state/decisions.md` (Stage 9 exception record) reference

## Allowed files

- `.agentsflower/tools/`
- `.agentsflower/docs/project-rules.md`
- `.agentsflower/tests/`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] C-01: The exception mechanism cannot launch a worker today (prove by invocation).
- [ ] C-02: project-rules.md records the provision as closed, dated.
- [ ] C-03: Stage 9 audit/decision records remain readable (history not deleted).
- [ ] C-04: Regression coverage executes nonzero refusal cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
