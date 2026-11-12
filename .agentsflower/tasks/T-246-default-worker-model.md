# T-246: Default worker model application (F07a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-246-default-worker-model
Worktree: E:/Projects/AgentFlow/worktrees/t-246-default-worker-model
Resume: none

## Goal

`set_default_worker_model` must apply the configured default to new tasks that declare no explicit model, while an explicit per-task choice is never overridden. The application must respect model admission (a disabled/unsupported default cannot be silently applied).

## Read first

- `.agentsflower/tools/studio.py` (`set_default_worker_model`, task creation)
- `.agentsflower/tools/route.py` (admission reference)
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] M-01: New task without explicit Model gets the configured default.
- [ ] M-02: Task with explicit Model keeps it unchanged.
- [ ] M-03: A disabled/unsupported default is refused visibly rather than silently applied.
- [ ] M-04: Regression coverage executes nonzero default/explicit cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
