# T-458: Review dashboard demo TZ fixture normalization (review tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-455
Independent check: none
Branch: t-458-review-t455
Worktree: E:/Projects/AgentFlow/worktrees/t-458-review-t455
Resume: none
Verifies: T-455 @ 81f775f076b76dfc2bbf6a972020d47b2b5a5aa8

## Goal

Independently review T-455 artifact 81f775f076b76dfc2bbf6a972020d47b2b5a5aa8 by
checklist in a disposable checkout: (1) `git show
81f775f076b76dfc2bbf6a972020d47b2b5a5aa8` - only `.agentsflower/tests/test_dashboard.py`
changed, inside its Allowed files; (2) the helpers make the comparison
offset-independent: `_instant` converts every offset-aware ISO string on both
the actual and the expected side to an epoch instant before comparing, so the
rendered local offset never enters the comparison; (3) the `created`/`updated`
expectations are recomputed from the pinned instants in the machine's local
offset with the same semantics build.py uses (`days()` local renders; `updated`
= `endAt` date for final rows, `createdAt`+2d for the rest); (4) no re-pin:
GOLDEN_DEMO keeps its original `+03:00` instants verbatim; (5) the ambient-TZ
audit covers the whole class in this file (every locally rendered datetime
field), and fields copied verbatim from fixture input were correctly left
alone; (6) run the task's Checks in the checkout and record results.

## Read first

- `.agentsflower/tasks/T-455-dashboard-demo-tz-fixture.md` (contract under test, Result at 81f775f076b76dfc2bbf6a972020d47b2b5a5aa8)
- `.agentsflower/tests/test_dashboard.py` (the diff under review: `_instant`, `_local_date`, the updated test)
- `.agentsflower/dashboard/build.py` (`days()` rendering and which fields are copied verbatim)

## Allowed files

- `.agentsflower/tasks/.runtime/T-458.evidence/` (evidence output only; name files `T-458.*`)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"` (in a checkout of 81f775f076b76dfc2bbf6a972020d47b2b5a5aa8)

## Acceptance criteria

- R-01: [review] only `test_dashboard.py` changed and it stays inside the task's Allowed files; nothing under `.agentsflower/dashboard/` or any other file was touched
- R-02: [review] `_instant` (or the equivalent construction) makes every offset-aware ISO comparison epoch-based on BOTH sides of the assertion; `created`/`updated` derivation matches build.py's `days()`/endAt/createdAt+2d semantics - cite the lines
- R-03: [review] GOLDEN_DEMO still pins the original `+03:00` instants (no re-pin to the machine's seasonal offset); the new test is discriminating - fails pre-fix, passes at the artifact
- R-04: [review] the ambient-TZ audit is complete for this file: every locally rendered datetime field is covered by the normalization and every verbatim-copied field is correctly identified as such; no other test's behavior changed

## Result

<!-- Result lines: keep `evidence:` last on a line, only claimed paths after it;
     every claimed path must sit inside `.agentsflower/tasks/.runtime/T-458.evidence/`
     and be named `T-458.*`. Never put bare `N/N` tokens on an `evidence:` line. -->
