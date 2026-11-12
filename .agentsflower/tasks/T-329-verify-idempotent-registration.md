# T-329: Verify idempotent pool registration (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-233 @ f2969e2703310c3e57fdf9be0df271024f7b726b
Independent check: none - independent verifier

## Goal

Independently verify T-233's artifact at the exact SHA `f2969e2703310c3e57fdf9be0df271024f7b726b`
in a fresh detached checkout and session. T-233 made register_task_pool
idempotent: byte-identical contract replays return the same IDs and leave
Task Files, ledger rows and attempt state untouched, while non-identical
same-ID contracts still refuse atomically (T-232).

Procedure, fixed: (1) read the changed code and its caller surface at
this SHA; (2) drive the changed behavior with real inputs proving the
fixed semantics; (3) check error/edge paths are unchanged; (4) run the
Checks; (5) mutation check - temporarily break the fix and confirm the
new tests fail, restore, confirm green; (6) pre-fix baseline - drive the
same inputs on the parent commit and show the defect reproduced there;
(7) exercise the real caller chain end-to-end, not only unit seams.

## Acceptance criteria

- [ ] V-01: Re-registering an identical contract set returns the same
  IDs; file contents and ledger row (Status/Notes/Updated) are
  byte-identical before/after - reproduced via the real API surface.
- [ ] V-02: Replay preserves attempt state, Status and an appended
  Result on existing tasks.
- [ ] V-03: Non-identical same-ID contracts refuse atomically with no
  partial writes (T-232 behavior preserved).
- [ ] V-04: Mixed identical+new batch registers only the new tasks.
- [ ] V-90: Mutation check - temporarily break the fix and confirm the
  new tests fail; restore and confirm green.
- [ ] V-91: Pre-fix baseline - identical replay on the parent commit
  shows the old destructive/reset behavior; before/after evidence.
- [ ] V-92: `git diff --check` clean.
- [ ] V-93: Caller chain - driven through the real HTTP handler/
  register_task_pool entry, not only internals.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `git diff --check`

## Result
