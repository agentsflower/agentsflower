# T-328: Review foreign staged files excluded (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-241 @ fd9f616220503dd1bc3ff70876848136b36ebec2
Independent check: none - independent reviewer

## Goal

Independent code review of T-241's artifact at the exact SHA `fd9f616220503dd1bc3ff70876848136b36ebec2`
in a fresh detached checkout. This is REVIEW, not functional testing: read
the diff closely and judge scope fidelity, regression coverage quality,
and hidden behavior. Report findings; do not modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - every changed file is inside the task's
  Allowed list; nothing else changed.
- [ ] R-02: No weakened or deleted tests; new coverage asserts real
  behavior (not just shapes) for each acceptance criterion.
- [ ] R-03: The mechanism is correct for the stated defect - verified
  against the code/spec, not assumed; the throwaway-index commit-tree
  path cannot leak or corrupt the caller's index; adjacent git plumbing
  preserved.
- [ ] R-04: Error handling and classification preserved: failure shapes
  identical to before the change (dry-run, in-repo, write-error paths).
- [ ] R-05: No hidden behavior: no unrelated edits, no debug leftovers,
  no commented-out logic, no new network/destructive calls; the
  plumbing change does not bypass user commit hooks in a way that
  changes documented behavior.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"`
- `git diff --check`

## Result
