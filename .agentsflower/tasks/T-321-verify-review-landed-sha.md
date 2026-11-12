# T-321: Verify review landed SHA (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-275 @ 9751465ec3763a29af035ec148b5986bc605ae9b
Independent check: none - independent verifier

## Goal

Independently verify T-275's artifact at the exact SHA `9751465ec3763a29af035ec148b5986bc605ae9b` in a fresh
detached checkout and session. T-275 made the gate verify carrier tasks honestly: "Independent check: none - T-NNN" requires the referenced task done AND the carrier diff content-equivalent to the verified artifact; a merge-resolution difference demands a fresh tester.

Procedure, fixed: (1) read the changed code and its caller surface at
this SHA; (2) drive the changed behavior with real inputs proving the
fixed semantics; (3) check error/edge paths are unchanged; (4) run the
Checks; (5) mutation check - temporarily break the fix and confirm the
new tests fail, restore, confirm green; (6) pre-fix baseline - drive the
same inputs on the parent commit and show the defect reproduced there;
(7) exercise the real caller chain end-to-end, not only unit seams.

## Acceptance criteria

- [ ] V-01: Carrier with none - T-NNN, referenced task done, identical
  content on relevant paths -> verify passes as before.
- [ ] V-02: Carrier whose merge resolution produced content not in the
  verified artifact -> verify fails with a reason naming the needed
  fresh check.
- [ ] V-03: none - plain reason without a task ref keeps current behavior.
- [ ] V-04: none - T-NNN whose referenced task is NOT done fails.
- [ ] V-05: Regression coverage executes nonzero cases for the four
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

- `python -m unittest discover -s .agentsflower/tests -p "test_gate.py"`
- `git diff --check`

## Result
