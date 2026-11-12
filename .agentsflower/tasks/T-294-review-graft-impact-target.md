# T-294: Review graft impact target (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Verifies: T-258 @ 6f6b8057be6e458687dbe0d50b0f39631ff7e738
Independent check: none - independent reviewer

## Goal

Independent code review of T-258's artifact at the exact SHA
`6f6b8057be6e458687dbe0d50b0f39631ff7e738` in a fresh detached checkout.
This is REVIEW, not functional testing: read the diff closely and judge
scope fidelity, regression coverage quality, and hidden behavior.
Report findings; do not modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - every changed file is inside the task's
  Allowed list (graft.py + test_graft.py); nothing else changed.
- [ ] R-02: No weakened or deleted tests; new coverage asserts the
  actual argv (not just output shape) per target.
- [ ] R-03: The blast call now carries the file target in the graft
  CLI's documented form (verified against the graft spec/docs, not
  a guessed flag); symbol path unchanged.
- [ ] R-04: Error handling preserved: the classified failure shapes
  (missing graft, CLI error, bad target) are identical to before.
- [ ] R-05: No hidden behavior: no unrelated edits, no debug leftovers,
  no commented-out logic, no new network/destructive calls.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_graft.py"`
- `git diff --check`

## Result
