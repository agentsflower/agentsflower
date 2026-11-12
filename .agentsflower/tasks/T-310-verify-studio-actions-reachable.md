# T-310: Verify studio actions reachable (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-261 @ 39f9afab7d952f13f9c65d1aa0598c4f57f3190b
Independent check: none - independent verifier

## Goal

Independently verify T-261's artifact at the exact SHA `39f9afab7d952f13f9c65d1aa0598c4f57f3190b` in a fresh
detached checkout and session. T-261 made Studio frontend actions reachable: the synthesize control and search handler must reach their real API endpoints; no rendered control may silently do nothing.

Procedure, fixed: (1) read the changed code and its caller surface at
this SHA; (2) drive the changed behavior with real inputs proving the
fixed semantics; (3) check error/edge paths are unchanged; (4) run the
Checks; (5) mutation check - temporarily break the fix and confirm the
new tests fail, restore, confirm green; (6) pre-fix baseline - drive the
same inputs on the parent commit and show the defect reproduced there;
(7) exercise the real caller chain end-to-end, not only unit seams.

## Acceptance criteria

- [ ] V-01: The synthesize action's rendered control issues the real
  API call with a verifiable endpoint and payload.
- [ ] V-02: The search control filters/queries through a real handler and
  produces visible results or an explicit empty state.
- [ ] V-03: No rendered control silently does nothing - each bound action
  reaches its API or is proven bound to an existing element and handler.
- [ ] V-04: Executable coverage drives the reachable paths where a harness
  exists; otherwise manual-verification evidence is stated.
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

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `git diff --check`

## Result
