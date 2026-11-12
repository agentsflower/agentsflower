# T-247: Disabled models refused in chat (F07b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-246
Independent check: tester
Branch: t-247-disabled-models-refused
Worktree: E:/Projects/AgentFlow/worktrees/t-247-disabled-models-refused
Resume: none

## Goal

`execute_chat_query` must refuse a disabled platform/model BEFORE issuing any external call - the refusal must be a visible error in history/UI, not a silent fallback to another model.

## Read first

- `.agentsflower/tools/studio.py` (`execute_chat_query` model selection)
- `.agentsflower/tools/route.py` (supported/admission reference)
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] R-01: Disabled model request refuses before any external call (prove no subprocess/
  HTTP issued).
- [ ] R-02: Refusal is recorded as an error in chat history, not success or silent substitution.
- [ ] R-03: Enabled models proceed normally.
- [ ] R-04: Regression coverage executes nonzero refusal cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
