# T-300: Review positive inference evidence (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Verifies: T-249 @ d854280dcf4b7638d2596307add1eaab499670dd
Independent check: none - independent reviewer

## Goal

Independent code review of T-249's artifact at the exact SHA
`d854280dcf4b7638d2596307add1eaab499670dd` in a fresh detached checkout.
This is REVIEW, not functional testing: read the diff closely and judge
scope fidelity, regression coverage quality, and hidden behavior.
Report findings; do not modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - every changed file inside the Allowed
  list (run_task.py + test_run_task.py); nothing else changed.
- [ ] R-02: No weakened or deleted tests; new coverage drives the
  empty/echo/help/genuine cases for real.
- [ ] R-03: The evidence rule can't be bypassed by the shapes it bans:
  whitespace-only output, echoed prompt with trailing noise, a help
  banner followed by a short answer - reason about each; the heuristic
  is not trivially gameable.
- [ ] R-04: The probe timeout and failure classifications are
  preserved; no probe-path slowdown added unbounded.
- [ ] R-05: No hidden behavior: no unrelated edits, no debug leftovers,
  no commented-out logic, no new network calls beyond the probe.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"`
- `git diff --check`

## Result
