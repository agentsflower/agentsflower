# T-256: Unified reserve selection (F11b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-255
Independent check: tester
Branch: t-256-unified-reserve-selection
Worktree: E:/Projects/AgentFlow/worktrees/t-256-unified-reserve-selection
Resume: none

## Goal

Reserve/failover candidate selection in `failover.py`, `route.py` and `tick.py` must share one routing decision: the duplicated static candidate tables are replaced by the shared routing result, and a locally-unsupported backend is never offered as a worker candidate.

## Read first

- `.agentsflower/tools/failover.py` (`resolve_failover_candidate`, FAILOVER_TIERS)
- `.agentsflower/tools/route.py` (candidate/backup selection)
- `.agentsflower/tools/tick.py` (limit bookkeeping used for holds)
- `.agentsflower/tests/test_failover.py`, `test_route.py`, `test_tick.py`

## Allowed files

- `.agentsflower/tools/failover.py`
- `.agentsflower/tools/route.py`
- `.agentsflower/tools/tick.py`
- `.agentsflower/tests/test_failover.py`
- `.agentsflower/tests/test_route.py`
- `.agentsflower/tests/test_tick.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] U-01: Failover and route/backup selection draw candidates from the same routing source
  (single source of truth, not copied tables).
- [ ] U-02: A backend unsupported locally is never offered as a failover candidate.
- [ ] U-03: Held/limited candidates (T-255 states) are skipped or honestly reported, per routing.
- [ ] U-04: Regression coverage executes nonzero unified-selection cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
