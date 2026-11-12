# T-306: Verify dashboard snapshot completeness (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-269 @ 7505559086ab6b38f52fefabdabd9a866157a25f
Independent check: none - independent verifier

## Goal

Independently verify T-269's artifact at the exact SHA `7505559086ab6b38f52fefabdabd9a866157a25f` in a fresh
detached checkout and session. T-269 completed dashboard snapshot coverage (index, graph, roadmap), explicit gap reporting, safe restore() of older versions, and removed stale .agentflow usage text.

Procedure, fixed: (1) read the changed code and its caller surface at
this SHA; (2) drive the changed behavior with real inputs proving the
fixed semantics; (3) check error/edge paths are unchanged; (4) run the
Checks; (5) mutation check - temporarily break the fix and confirm the
new tests fail, restore, confirm green; (6) pre-fix baseline - drive the
same inputs on the parent commit and show the defect reproduced there;
(7) exercise the real caller chain end-to-end, not only unit seams.

## Acceptance criteria

- [ ] V-01: A generated snapshot contains working index, graph and
  roadmap views - every asset each view references is present.
- [ ] V-02: Asset versions are consistent across the three views (no view
  rendered against a different asset set).
- [ ] V-03: A snapshot produced when one source is missing reports the gap
  explicitly, not silently.
- [ ] V-04: restore() on a version lacking roadmap files restores current
  sources unchanged with per-file notes (skip-missing branch).
- [ ] V-05: No stale .agentflow/dashboard path remains in snapshot.py
  usage text.
- [ ] V-90: Mutation check - temporarily break the fix and confirm the
  new tests fail; restore and confirm green.
- [ ] V-91: Pre-fix baseline - the same inputs on the parent commit
  reproduce the original defect; show before/after evidence.
- [ ] V-92: `git diff --check` clean; the known environmental
  test_git_init_dry_run_creates_nothing failure is not a defect of this
  artifact (documented: temp fixtures sit inside the user-profile git
  work tree on this host, fails identically on the unmodified base).
- [ ] V-93: Caller chain - drive the change through its real entry
  point/caller end-to-end and confirm the fixed semantics reach the
  caller's observable output.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"`
- `git diff --check`

## Result
