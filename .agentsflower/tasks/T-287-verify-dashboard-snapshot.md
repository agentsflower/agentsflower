# T-287: Verify dashboard snapshot complete (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=medium
Stage: 10
Depends on: none
Verifies: T-269 @ 8bd023b8e73d37a98662721fa598309d640c30b8
Independent check: none - independent verifier

## Goal

Independently verify T-269's artifact at the exact SHA
`8bd023b8e73d37a98662721fa598309d640c30b8` in a fresh detached checkout
and session. T-269 completed `.agentsflower/dashboard/snapshot.py`
coverage (F17a): snapshots capture index + graph + roadmap with
consistent templates/CSS/JS and report gaps explicitly.

Procedure, fixed: (1) read snapshot.py's CLI/save entry to learn how a
snapshot is produced (or drive it via the test file's fixtures); (2)
produce a snapshot and list the captured tree -> index, graph and
roadmap views all present with their referenced assets; (3) remove or
rename one view's source in a fixture and reproduce -> explicit gap
report (stdout and/or NOTE.txt), no silent partial; (4) restore an
older pre-roadmap version fixture -> skips absent files with a clear
note, no crash; (5) run the Checks.

## Acceptance criteria

- [ ] V-01: Generated snapshot contains index + graph + roadmap with
  every referenced asset present.
- [ ] V-02: The three views use one consistent template/CSS/JS asset
  set (per the live templates' references).
- [ ] V-03: Missing view source -> explicit gap report, not silent
  partial output.
- [ ] V-04: `python -m unittest discover -s .agentsflower/tests -p
  "test_dashboard.py"` passes; `git diff --check` clean; the known
  environmental test_install.py failure is not a defect of this
  artifact.
- [ ] V-05: Mutation check - in the disposable checkout, drop one view
  from SOURCES/PAGES and confirm the completeness tests FAIL; restore
  and confirm green.
- [ ] V-06: Pre-fix baseline - at the artifact's parent commit, a
  generated snapshot omits the roadmap view (the defect); show
  before/after evidence.
- [ ] V-07: Restore roundtrip - snapshot the live dashboard, restore it
  into a second location, and verify the restored views are
  byte-complete and navigable (no missing asset references).

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
