# T-295: Verify project new git root (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Verifies: T-242 @ d82cfe02cc4c5372315792a66a78e43e0a21406a
Independent check: none - independent verifier

## Goal

Independently verify T-242's artifact at the exact SHA
`d82cfe02cc4c5372315792a66a78e43e0a21406a` in a fresh detached checkout
and session. T-242 fixed `cli.py cmd_project` (F05b): `project new`
inside a foreign git work tree must not silently adopt the parent repo -
it refuses with the parent root named and an explicit opt-in, or follows
the documented standalone path.

Procedure, fixed: (1) in the checkout's temp area, `git init` a PARENT
repo, then run `cli.py project new <parent>/child` (or the agentsflower
entry it maps to) -> non-zero exit, message naming the parent root and
the `--inside-repo` opt-in, installer NOT invoked (verify no child
`.agentsflower/` appeared); (2) repeat WITH the explicit opt-in flag ->
install proceeds deliberately; (3) `project new` in a dir outside any
work tree -> standalone behavior unchanged; (4) inside the target's OWN
repo -> unchanged; (5) mutation: remove the rev-parse guard and confirm
the new tests FAIL; (6) baseline at the parent commit shows silent
adoption; (7) run the Checks.

## Acceptance criteria

- [ ] V-01: Foreign-work-tree `project new` refuses: non-zero, names
  the parent root + opt-in, installer not invoked (no `.agentsflower/`
  created).
- [ ] V-02: Explicit `--inside-repo` opt-in installs deliberately
  inside the parent.
- [ ] V-03: Outside any work tree and inside the target's own repo,
  behavior unchanged.
- [ ] V-04: `python -m unittest discover -s .agentsflower/tests -p
  "test_cli.py"` passes; regression cases execute.
- [ ] V-05: Mutation check - dropping the guard makes the new tests
  FAIL; restore and confirm green.
- [ ] V-06: Pre-fix baseline - at the parent commit the same fixture
  silently adopts the parent (the defect); before/after evidence.
- [ ] V-07: `git diff --check` clean; the known environmental
  test_install.py failure is not a defect of this artifact.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_cli.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
