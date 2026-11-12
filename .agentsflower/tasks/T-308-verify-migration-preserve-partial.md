# T-308: Verify migration preserve partial (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-237 @ b489378d97f8a19699965fe9d69990409f2e0f9e
Independent check: none - independent verifier

## Goal

Independently verify T-237's artifact at the exact SHA `b489378d97f8a19699965fe9d69990409f2e0f9e` in a fresh
detached checkout and session. T-237 made interrupted migration preserve populated project-owned state/ and tasks/ data when a partial .agentsflower/ exists beside .agentflow/ (richer/real file wins on merge-protected subtrees).

Procedure, fixed: (1) read the changed code and its caller surface at
this SHA; (2) drive the changed behavior with real inputs proving the
fixed semantics; (3) check error/edge paths are unchanged; (4) run the
Checks; (5) mutation check - temporarily break the fix and confirm the
new tests fail, restore, confirm green; (6) pre-fix baseline - drive the
same inputs on the parent commit and show the defect reproduced there;
(7) exercise the real caller chain end-to-end, not only unit seams.

## Acceptance criteria

- [ ] V-01: Fixture with populated legacy state/tasks plus partial
  canonical stubs: after install the real ledger rows and Task Files are
  active, not orphaned.
- [ ] V-02: When canonical state is richer it still wins (normal
  partial-migration regression).
- [ ] V-03: Clean migration (no .agentsflower) renames wholesale; fresh
  install unchanged.
- [ ] V-04: Regression coverage executes nonzero cases for the three
  scenarios above.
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
