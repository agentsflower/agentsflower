# T-355: Failover consumes shared candidate source (F11b leaf)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-354
Independent check: tester
Branch: t-355-failover-consumes-shared
Worktree: E:/Projects/AgentFlow/worktrees/t-355-failover-consumes-shared
Resume: none

## Goal

Consumer leaf of T-256 (Jev Hard 1.78 -> T-354 + T-355).
`failover.py`'s `resolve_failover_candidate` currently draws from its
own static `FAILOVER_TIERS` table - a duplicate of route.py's
selection data. Replace it with T-354's shared candidate-selection
result so failover and routing draw from ONE source: a locally-
unsupported backend is never offered as a failover candidate, and
held/limited candidates are skipped or honestly reported exactly as
routing reports them.

Scope: `.agentsflower/tools/failover.py` (the switch + any
compatibility shim FAILOVER_TIERS callers still need) and its tests.
The shared API itself belongs to T-354 - do not modify route.py/tick.py.

## Read first

- `.agentsflower/tools/failover.py` `resolve_failover_candidate`,
  `FAILOVER_TIERS`
- `.agentsflower/tools/route.py` T-354's shared selection result
- `.agentsflower/tests/test_failover.py`, `test_route.py`

## Allowed files

- `.agentsflower/tools/failover.py`
- `.agentsflower/tests/test_failover.py`

## Do not touch

- `route.py`, `tick.py`, other tests (T-354); other tools, state
  files, remotes.

## Acceptance criteria

- [ ] U-01: `resolve_failover_candidate` draws candidates from the
  shared routing result - `FAILOVER_TIERS` as an independent source
  of truth is gone (a kept constant is only a compatibility shim,
  documented as such).
- [ ] U-02: A backend unsupported locally is never returned as a
  failover candidate - demonstrated with a fixture where the static
  table WOULD have offered it.
- [ ] U-03: Held/limited candidates are skipped or honestly reported
  identically to routing's report for the same state.
- [ ] U-04: Regression coverage executes nonzero unified-selection
  cases including the unsupported-backend and held-candidate paths.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
