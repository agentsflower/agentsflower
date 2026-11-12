# T-323: Verify jev JSON type safety (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-254 @ 8c116488a7135d21ae331bc9f74c8bee98c67b1a
Independent check: none - independent verifier

## Goal

Independently verify T-254's artifact at the exact SHA `8c116488a7135d21ae331bc9f74c8bee98c67b1a` in a fresh
detached checkout and session. T-254 made route.py ask() validate the Jev HTTP 200 body is a dict carrying an answers object before indexing; any other shape persists a failed diagnostic assessment instead of TypeError.

Procedure, fixed: (1) read the changed code and its caller surface at
this SHA; (2) drive the changed behavior with real inputs proving the
fixed semantics; (3) check error/edge paths are unchanged; (4) run the
Checks; (5) mutation check - temporarily break the fix and confirm the
new tests fail, restore, confirm green; (6) pre-fix baseline - drive the
same inputs on the parent commit and show the defect reproduced there;
(7) exercise the real caller chain end-to-end, not only unit seams.

## Acceptance criteria

- [ ] V-01: HTTP 200 with top-level list/null/string/number body ->
  persisted failed assessment (or NoDecision) with diagnosable reason;
  no uncaught TypeError or KeyError.
- [ ] V-02: HTTP 200 object missing answers -> same safe failure path.
- [ ] V-03: A well-formed response still routes and persists as before.
- [ ] V-04: Coverage executes nonzero cases via the injected opener for
  each malformed shape and the healthy one.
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

- `python -m unittest discover -s .agentsflower/tests -p "test_route.py"`
- `git diff --check`

## Result
