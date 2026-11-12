# T-288: Review MV3 CSP rules (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Verifies: T-271 @ 6dceb9728d967984c3a5f2166360e133d5eb936d
Independent check: none - independent reviewer

## Goal

Independent code review of T-271's artifact at the exact SHA
`6dceb9728d967984c3a5f2166360e133d5eb936d` in a fresh detached checkout.
This is REVIEW, not functional testing: read the diff closely and judge
scope fidelity, regression coverage quality, and hidden behavior.
Report findings; do not modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - every changed file is inside the task's
  Allowed list (mv3_lint.py + its tests); nothing else changed.
- [ ] R-02: No weakened or deleted tests; new regression tests genuinely
  exercise the linter end-to-end (subprocess/real invocations, not
  tautologies).
- [ ] R-03: Token logic is exact-match (not substring) for banned
  tokens; the remote-source rule applies only to the script-governing
  directive; no over-broad matching introduced.
- [ ] R-04: No hidden behavior: no unrelated edits, no debug leftovers,
  no secrets, no commented-out logic, no network/destructive calls added.
- [ ] R-05: Edge cases sane: empty CSP, missing script-src (default-src
  fallback), MV2/manifest absence, case sensitivity.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_mv3_lint.py"`
- `git diff --check`

## Result
