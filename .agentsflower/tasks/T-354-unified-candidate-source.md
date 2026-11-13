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
Outcome: completed
Change: 09e7cb2 on t-354-unified-candidate-source
Files:
- .agentsflower/tools/route.py - new shared_failover_candidates(cfg, required_effort=None,
  complexity=None, role="developer", avoid_tool=None, today=None) right after admission_order
  (route.py:243): the single ordered failover/reserve candidate source, built from the same
  inputs admission_order and recommended_order use - the cfg 'options' catalogue, 'prefer'
  CLIs, the 'recommended' per-tier order, static_reason (role/window/tester independence),
  adequate_reason (effort and max_complexity; required_effort None resolves to the project
  floor's effort), the local cli_usable flags, and machine_capacity.limit_until on each
  option's quota_group (the registry tick.py record_limit writes - T-255's hold signal, so
  tick.py needed no field). Returns {"required", "candidates", "excluded"}: candidates are
  the statically eligible, adequate options in admission order, each carrying option, tool,
  resolved model/effort/resolved_tier (its own ceiling when adequate only below the default
  tier), quota_group, usable_locally, held_state/held_until, state (held|missing|unknown per
  T-255) and reason; excluded honestly reports role/window/below-requirement rejects. Pure
  addition - no existing caller touched.
- .agentsflower/tests/test_route.py - SharedFailoverCandidatesTests (4 tests): admission
  ordering + resolved identity + exclusion reasons + quota-group pass-through; held vs
  missing honest marking (usable_locally, held_until, reason); ceiling resolution with no
  requirement; floor effort as the unstated requirement.
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> fail (730 passed / 1 failed of 731,
  6 skipped; the failure is pre-existing and unrelated - see Found, not fixed)
- `git diff --check` -> pass
Criteria:
- U-01: pass - shared_failover_candidates returns one result carrying ordered candidates,
  usable_locally and held_state/held_until from the same sources admission_order and
  recommended_order already use; verified by SharedFailoverCandidatesTests and a live run
  against the real model-options.json (devin-swe-2 first, configured order follows).
- U-02: pass - codex/claude window-expired options and below-requirement options never
  appear in candidates; they land in 'excluded' with reasons; no-executable tools are
  marked usable_locally=False, state 'missing'.
- U-03: pass - an observed hold on the option's quota group (machine_capacity.limit_until,
  the same signal tick.py records and live_reason consults) yields held_state 'held',
  held_until, state 'held', usable_locally False, reason 'limited until ...'; verified by
  test_held_and_missing_states_are_honest.
- U-04: pass - the change is an addition only; all pre-existing route tests pass unchanged
  (RouteTests 16/16, plus the rest of the suite except the pre-existing failure below).
Found, not fixed:
- test_worker_watchdog.WorkerWatchdogTests.test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease
  fails on this host ("managed descendant survived the watchdog"), identically on the main
  checkout at 803f0f8 without this change; already tracked by T-350 watchdog-kill-diagnosis.
  run_task.py/test_worker_watchdog.py are outside Allowed files.
Proposed memory updates:
- none new - the watchdog failure is already covered by T-350; T-355 can consume
  shared_failover_candidates() to replace FAILOVER_TIERS (its local-tier entries are not in
  the options catalogue and stay local_adapter's job).
