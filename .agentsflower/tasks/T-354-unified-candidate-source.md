# T-354: Unified candidate-selection source (F11b leaf)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-255
Independent check: tester
Branch: t-354-unified-candidate-source
Worktree: E:/Projects/AgentFlow/worktrees/t-354-unified-candidate-source
Resume: none

## Goal

Producer leaf of T-256 (Jev Hard 1.78 -> T-354 + T-355). Concrete
defect: `failover.py` `FAILOVER_TIERS` (~line 32) is a STATIC table
duplicating what `route.py` already derives live - it names tools the
local project cannot run (e.g. `claude`, `codex` - statically
excluded in model-options.json `until` fields) and knows nothing of
held/limited states.

This leaf: expose ONE reusable function in `route.py` - call it
`shared_failover_candidates(cfg, required_effort=None)` (name yours,
document it) - that returns the ordered failover-eligible candidate
list derived from the SAME sources `admission_order` (~228) and
`recommended_order` already use: the `options` catalogue in
model-options.json, local `usable` flags, and held/limited state per
T-255's honest semantics. Each returned entry carries at minimum:
`tool`, `model`, `usable_locally` (bool/reason), `held_state` (per
tick.py bookkeeping). Existing route/backup callers keep their exact
current behavior - this is an ADDITION, not a refactor of
`admission_order`.

Scope: `.agentsflower/tools/route.py` (the new function) +
`.agentsflower/tools/tick.py` ONLY if the shared result needs a
hold-state field it does not already carry. The failover.py consumer
switch is T-355's job - do not change it here.

## Read first

- `.agentsflower/tools/route.py` candidate/backup selection
- `.agentsflower/tools/failover.py` FAILOVER_TIERS + `resolve_failover_candidate`
  (the consumer's shape - the shared result must cover what it needs)
- `.agentsflower/tools/tick.py` (limit bookkeeping for holds)
- `.agentsflower/tests/test_route.py`, `test_failover.py`

## Allowed files

- `.agentsflower/tools/route.py`
- `.agentsflower/tools/tick.py`
- `.agentsflower/tests/test_route.py`
- `.agentsflower/tests/test_tick.py`

## Do not touch

- `.agentsflower/tools/failover.py` and `test_failover.py` (T-355);
  other tools, state files, remotes.

## Acceptance criteria

- [ ] U-01: `route.py` exposes a single shared candidate-selection
  result (function/API) carrying: ordered candidates, local support
  status, and held/limited state per T-255's honest semantics -
  sufficient for a failover consumer without a second table.
- [ ] U-02: Locally-unsupported backends are excluded or marked
  unusable IN the shared result (never offered downstream).
- [ ] U-03: Held/limited candidates are skipped or honestly reported
  inside the shared result, matching T-255's states.
- [ ] U-04: Existing route/backup behavior is unchanged for its
  current callers (regression guard).

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
