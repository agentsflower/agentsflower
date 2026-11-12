# T-248: Unified model admission policy (F07c)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-247
Independent check: tester
Branch: t-248-unified-model-admission
Worktree: E:/Projects/AgentFlow/worktrees/t-248-unified-model-admission
Resume: none

## Goal

Launch (run_task.py), Jev routing (route.py) and Studio chat (studio.py) must enforce ONE model admission policy: project flags and the supported-backend set are honored identically at every entry, including the Jev backup path - no entry admits a model another refuses.

## Read first

- `.agentsflower/tools/route.py` (admission decision)
- `.agentsflower/tools/run_task.py` (launch admission)
- `.agentsflower/tools/studio.py` (chat model selection)
- `.agentsflower/tests/test_route.py`, `test_run_task.py`, `test_studio.py`

## Allowed files

- `.agentsflower/tools/route.py`
- `.agentsflower/tools/run_task.py`
- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_route.py`
- `.agentsflower/tests/test_run_task.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] U-01: One shared admission check used by launch, routing selection and backup, and chat.
- [ ] U-02: A model refused at launch is equally refused in chat/routing (and vice versa) under the
  same project flags.
- [ ] U-03: Backup selection honors the same policy; allowed models keep working.
- [ ] U-04: Regression coverage executes nonzero cross-entry parity cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
