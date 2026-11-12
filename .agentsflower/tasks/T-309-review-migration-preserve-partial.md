# T-309: Review migration preserve partial (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-237 @ b489378d97f8a19699965fe9d69990409f2e0f9e
Independent check: none - independent reviewer

## Goal

Independent code review of T-237's artifact at the exact SHA `b489378d97f8a19699965fe9d69990409f2e0f9e` in a
fresh detached checkout. This is REVIEW, not functional testing: read the
diff closely and judge scope fidelity, regression coverage quality, and
hidden behavior. Report findings; do not modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - every changed file is inside the task's
  Allowed list; nothing else changed.
- [ ] R-02: No weakened or deleted tests; new coverage asserts real
  behavior (not just shapes) for each acceptance criterion.
- [ ] R-03: The mechanism is correct for the stated defect - verified
  against the code/spec, not assumed; adjacent paths preserved.
- [ ] R-04: Error handling and classification preserved: failure shapes
  identical to before the change.
- [ ] R-05: No hidden behavior: no unrelated edits, no debug leftovers,
  no commented-out logic, no new network/destructive calls.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"`
- `git diff --check`

## Result
