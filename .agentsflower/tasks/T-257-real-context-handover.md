# T-257: Real context handover (F11c)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-256
Independent check: tester
Branch: t-257-real-context-handover
Worktree: E:/Projects/AgentFlow/worktrees/t-257-real-context-handover
Resume: none

## Goal

The failover/switch handover message must follow a real supported transition: it is only produced when an actual candidate switch occurred, and carries saved context from the previous attempt - not a canned message on an unperformed switch.

## Read first

- `.agentsflower/tools/failover.py` (switch message site)
- `.agentsflower/tools/run_task.py` (attempt/launch context)
- `.agentsflower/tests/test_failover.py`

## Allowed files

- `.agentsflower/tools/failover.py`
- `.agentsflower/tools/run_task.py`
- `.agentsflower/tests/test_failover.py`
- `.agentsflower/tests/test_run_task.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] H-01: Handover message is produced only after a real supported transition to a
  different candidate.
- [ ] H-02: The message carries actual saved context (prior attempt state), verifiable in content.
- [ ] H-03: No-switch paths produce no handover message.
- [ ] H-04: Regression coverage executes nonzero switch/no-switch cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
