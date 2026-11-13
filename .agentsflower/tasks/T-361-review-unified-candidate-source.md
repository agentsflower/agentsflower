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
