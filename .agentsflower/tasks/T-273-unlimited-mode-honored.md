# T-273: Real unlimited mode honored (F20a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-273-unlimited-mode-honored
Worktree: E:/Projects/AgentFlow/worktrees/t-273-unlimited-mode-honored
Resume: none

## Goal

`WORKER_TIMEOUT=0`/`TASK_TIMEOUT=0` must produce deadline=null end-to-end for new launches: no stale 2400s default may be silently inherited via attempt records, launch config files, or cached state. Verify the recorded `workerTimeout`/`deadline` on a real launch path and prove positive explicit values still impose bounds.

## Read first

- `.agentsflower/tools/run_task.py` (`worker_bound`, `attempt_deadline`, record write)
- `.agentsflower/tests/test_run_task.py` (timeout tests)
- Launch configuration files read by run_task.py

## Allowed files

- `.agentsflower/tools/run_task.py`
- `.agentsflower/tests/test_run_task.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] L-01: With both env values 0/unset, a new attempt records deadline=null and
  workerTimeout=None - proven on the recorded attempt, not the code path alone.
- [ ] L-02: No launch path inherits a stale 2400/default where the operator set unlimited.
- [ ] L-03: Explicit positive AGENTFLOW_WORKER_TIMEOUT/AGENTFLOW_TASK_TIMEOUT still impose bounds.
- [ ] L-04: Regression coverage executes nonzero bounded/unbounded cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
