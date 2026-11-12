# T-297: Verify conflicting pool IDs refused (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Verifies: T-232 @ 0bc6a02353746317f2c964fe6f0303477ea104b2
Independent check: none - independent verifier

## Goal

Independently verify T-232's artifact at the exact SHA
`0bc6a02353746317f2c964fe6f0303477ea104b2` in a fresh detached checkout
and session. T-232 made `register_task_pool` refuse ID collisions with
different contract content BEFORE any write (F01a), preserving the
existing task's status/Result/SHA.

Procedure, fixed: (1) in the checkout, build a minimal register_task_pool
fixture per the code's own signature (temp root + a task record);
(2) register a pool reusing an existing ID with DIFFERENT contract
content -> refused before write, error names the ID; (3) verify the
existing record's file/bytes are unchanged; (4) register an all-new-ID
pool -> succeeds; (5) mutation: drop the conflict check and confirm the
new tests FAIL; (6) baseline at the parent commit shows the overwrite;
(7) run the Checks.

## Acceptance criteria

- [ ] V-01: Conflicting-ID registration is refused BEFORE any write;
  the error names the conflicted ID.
- [ ] V-02: The existing task's status/Result/SHA bytes are identical
  after the refusal.
- [ ] V-03: An all-new pool still registers normally.
- [ ] V-04: `python -m unittest discover -s .agentsflower/tests -p
  "test_studio.py"` passes; regression cases execute.
- [ ] V-05: Mutation check - removing the conflict check makes the new
  tests FAIL; restore and confirm green.
- [ ] V-06: Pre-fix baseline - at the parent commit the same fixture
  overwrites/duplicates (the defect); before/after evidence.
- [ ] V-07: `git diff --check` clean; the known environmental
  test_install.py failure is not a defect of this artifact.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
