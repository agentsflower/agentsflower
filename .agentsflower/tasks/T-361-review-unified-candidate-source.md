# T-361: Review unified candidate source (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-354 @ 09e7cb259e887feb038e6013400c220a1311c3cc
Independent check: none - independent reviewer

## Goal

Review-only verification of T-354's artifact at the exact SHA
`09e7cb259e887feb038e6013400c220a1311c3cc` in a fresh detached
checkout and session. Do not modify anything - review the change
for correctness, scope and honesty.

Read the diff `git show 09e7cb259e887feb038e6013400c220a1311c3cc`
and judge mechanically:

- `shared_failover_candidates` in route.py: does it read the same
  catalogue/prefer/recommended-order/static_reason/adequate_reason/
  cli_usable/machine_capacity.limit_until inputs admission_order
  and recommended_order already consume - or does it invent a
  second source of truth?
- Field completeness vs the Result's Files description (option,
  tool, resolved model/effort/resolved_tier, quota_group,
  usable_locally, held_state/held_until, state, reason; excluded).
- Edge behavior: required_effort=None resolving to the project
  floor's effort; options failing static eligibility or adequacy
  landing in excluded, not candidates; no-executable tools marked
  usable_locally=False/state 'missing'.
- Whether any existing caller or function was altered (the Result
  claims pure addition).
- Whether the 4 new tests actually assert what the criteria claim
  (read the asserts, not the names).
- Whether any Result claim is overstated vs the code.

## Acceptance criteria

- [ ] R-01: Single source - the function consumes the same inputs
  as admission_order/recommended_order; no duplicated divergent
  selection logic.
- [ ] R-02: Field and exclusion semantics match the Result's
  description exactly.
- [ ] R-03: Held/missing marking is honest (T-255 limit_until
  semantics) - a held group is never presented as usable.
- [ ] R-04: Pure addition verified - zero changes to existing
  callers/functions; the 4 tests assert the claimed behavior.
- [ ] R-05: No Result claim contradicts the code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (clean exit 0 in the detached checkout @ 09e7cb259e887feb038e6013400c220a1311c3cc; worktree clean before and after)
Criteria:
- R-01: pass - agentsflower/tools/route.py:243-293 shared_failover_candidates builds its result only through the same helpers routing uses: static_reason + adequate_reason for eligible/excluded admission_order (which consumes 'prefer' 'recommended' via recommended_order and Jev probabilities - called with {} here so ordering is prefer -> recommended-rank -> name as the docstring states) resolve_requirement/option_ceiling/EFFORT_ORDER for identity cli_usable and machine_capacity.limit_until for local state No duplicated selection logic no second catalogue Noted not a defect: it does not replicate eligibility()'s tester-independence re-admission fallback - an avoid_tool-excluded option lands in excluded with reason 'kept off <tool>...' which the docstring documents as the routing-contract restriction evidence: .agentsflower/tasks/.runtime/T-361.evidence/T-361.t354.diff
- R-02: pass - (live call against the real model-options.json) Emitted entry fields match the Result's Files description exactly: option tool model effort resolved_tier quota_group usable_locally held_state held_until state reason; excluded is a name->reason map holding every static (role/avoid_tool/from-until window) and adequacy (effort/max_complexity) reject Live run: codex-gpt-6.1-sol/claude-sonnet-5.5/claude-opus-5.5 excluded 'until 2026-10-17 has passed' devin-adaptive and three agy options excluded 'needs effort >= high...' - none appear in candidates evidence: .agentsflower/tasks/.runtime/T-361.evidence/T-361.live-run.txt
- R-03: pass - (route.py hunk) held (limit_until end) -> held_state 'held' held_until stamped state 'held' usable_locally False reason 'limited until <stamp>'; no executable -> state 'missing' usable_locally False reason 'no <tool> executable'; nothing ruling it out -> 'unknown' Same vocabulary and phrasing as T-255's failover.py _cloud_candidate_state (failover.py:82-106) and live_reason usable_locally is `end is None and cli` - a held group is never presented as usable evidence: .agentsflower/tasks/.runtime/T-361.evidence/T-361.t354.diff .agentsflower/tasks/.runtime/T-361.evidence/T-361.shared-tests.txt
- R-04: pass - git show --stat: route.py +53 (one insertion hunk after admission_order) test_route.py +86 (one import line extended + SharedFailoverCandidatesTests); zero changes to existing functions or callers; the new function has no callers yet (consumer switch is T-355's scope) The 4 tests assert exactly the claimed behaviors - admission ordering resolved identity exclusion reasons quota-group pass-through to limit_until held/missing honesty ceiling report with no requirement floor effort when None; all 4 pass RouteTests has exactly 16 methods all pass evidence: .agentsflower/tasks/.runtime/T-361.evidence/T-361.t354.diff .agentsflower/tasks/.runtime/T-361.evidence/T-361.shared-tests.txt .agentsflower/tasks/.runtime/T-361.evidence/T-361.full-suite-failure.txt
- R-05: pass - Every Result claim checked: signature/location (route.py:243) same-inputs list return shape {required candidates excluded} pure addition floor-effort resolution (live: required {'effort': 'high'} with required_effort=None) 'devin-swe-2 first configured order follows' (live output confirms) '730 passed / 1 failed of 731 6 skipped' (identical here: Ran 731 failures=1 skipped=6 the same test_worker_watchdog failure at line 269 'managed descendant survived the watchdog') 'RouteTests 16/16' and T-350 records that watchdog test failing on live main Nothing overstated evidence: .agentsflower/tasks/.runtime/T-361.evidence/T-361.live-run.txt .agentsflower/tasks/.runtime/T-361.evidence/T-361.full-suite-failure.txt
New defects (outside the task):
- none observed in the reviewed change. The pre-existing watchdog failure (tracked by T-350) reproduced identically in this checkout.
Cannot verify, needs:
- nothing - all criteria verified in the detached checkout.
Proposed memory updates:
- none.
