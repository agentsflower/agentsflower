# T-236: Effort passthrough to launch (F02b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-235
Independent check: tester
Branch: t-236-effort-passthrough
Worktree: E:/Projects/AgentFlow/worktrees/t-236-effort-passthrough
Resume: none

## Goal

The model+effort a generated/API task declares must reach the launch intact. Trace the value from Task File `Model:` through `gate.parse_model` into the worker launch; prove effort is not dropped, defaulted, or rewritten. Fix the earliest loss point only.

## Read first

- `.agentsflower/tools/studio.py` (task generation + launch call)
- `.agentsflower/tools/gate.py` (`parse_model`)
- `.agentsflower/tools/run_task.py` (model/effort use)

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tools/gate.py`
- `.agentsflower/tests/test_studio.py`
- `.agentsflower/tests/test_gate.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] E-01: A task declaring `Model: swe-2-max` (or equivalent non-default effort) launches with
  exactly that model/effort - proven at the launch boundary, not by parsing alone.
- [ ] E-02: Default/unspecified Model keeps current default behavior.
- [ ] E-03: Malformed model strings still refuse per parse_model rules.
- [ ] E-04: Regression coverage executes nonzero passthrough cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
