# T-253: Probe and worker profile parity (F09b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-252
Independent check: tester
Branch: t-253-probe-worker-profile-parity
Worktree: E:/Projects/AgentFlow/worktrees/t-253-probe-worker-profile-parity
Resume: none

## Goal

`resource_check`'s probes must exercise the same account/profile, model and effort the worker will actually use - probing a default profile while launching a different one is a false signal. Probe parameters must be derived from the task's effective launch config, and no secret material may be logged.

## Read first

- `.agentsflower/tools/run_task.py` (`resource_check`, launch config derivation)
- `.agentsflower/tests/test_run_task.py`

## Allowed files

- `.agentsflower/tools/run_task.py`
- `.agentsflower/tests/test_run_task.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] P-01: Probe and worker use identical account/profile/model/effort for a non-default
  task config - proven at the probe-construction site.
- [ ] P-02: Default-config tasks keep current probe behavior.
- [ ] P-03: No secret/token material appears in probe logs.
- [ ] P-04: Regression coverage executes nonzero parity cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
