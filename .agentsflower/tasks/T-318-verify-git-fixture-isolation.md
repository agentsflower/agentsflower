# T-318: Verify git fixture isolation (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-303 @ eaf6b23e381f241e35570203cb47f971b288aa19
Independent check: none - independent verifier

## Goal

Independently verify T-303's artifact at the exact SHA `eaf6b23e381f241e35570203cb47f971b288aa19` in a fresh detached checkout and session. T-303 isolated test_install.py git fixtures from enclosing repositories via GIT_CEILING_DIRECTORIES - this host's %TEMP% sits inside the user-profile git worktree, which previously leaked a parent HEAD into installer probes and made the whole-suite check exit 1 for every task.

Procedure, fixed: (1) read the changed code and its caller surface at
this SHA; (2) drive the changed behavior with real inputs proving the
fixed semantics; (3) check error/edge paths are unchanged; (4) run the
Checks; (5) mutation check - temporarily break the fix and confirm the
new tests fail, restore, confirm green; (6) pre-fix baseline - drive the
same inputs on the parent commit and show the defect reproduced there;
(7) exercise the real caller chain end-to-end, not only unit seams.

## Acceptance criteria

- [ ] V-01: test_git_init_dry_run_creates_nothing passes on this host
  (temp inside the user-profile git worktree) AND in an isolated temp -
  hermetic both ways, reproduced not just claimed.
- [ ] V-02: Isolation is GIT_CEILING_DIRECTORIES to the fixture temp root
  via patch.dict in setUp with matched cleanup - no product change, no
  assertion change, no skip.
- [ ] V-03: Every class with git-dependent temp fixtures is isolated;
  classes that intentionally test nested-repo/workspace behavior still
  work (inner .git found before the ceiling).
- [ ] V-04: The whole suite is green on this checkout (0 failures).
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

- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"`
- `git diff --check`

## Result
