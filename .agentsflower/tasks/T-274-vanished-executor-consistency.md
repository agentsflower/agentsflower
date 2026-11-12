# T-274: Vanished executor consistency (F20b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-273
Independent check: tester
Branch: t-274-vanished-executor-consistency
Worktree: E:/Projects/AgentFlow/worktrees/t-274-vanished-executor-consistency
Resume: none

## Goal

A gone or PID-reused worker process must never display as `running`: attempt state, machine-capacity leases, and dashboard/recovery views must agree - a dead PID is stopped/reconciled consistently everywhere it is observed.

## Read first

- `.agentsflower/tools/run_task.py` (`--status`, liveness check)
- `.agentsflower/tools/tick.py` (lease/reconcile)
- `.agentsflower/tools/dashboard/` (status display)
- `.agentsflower/tests/test_run_task.py`, `test_tick.py`

## Allowed files

- `.agentsflower/tools/run_task.py`
- `.agentsflower/tools/tick.py`
- `.agentsflower/tests/test_run_task.py`
- `.agentsflower/tests/test_tick.py`
- `.agentsflower/tests/test_dashboard.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] V-01: A recorded-running attempt whose PID is dead is reported stopped/exited, never
  running - at status, lease, and dashboard layers consistently.
- [ ] V-02: A PID reused by an unrelated process is not treated as the live worker.
- [ ] V-03: Genuinely-alive workers still report running.
- [ ] V-04: Regression coverage executes nonzero dead/reused-PID cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
