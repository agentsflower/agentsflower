# T-291: Verify meaningful JSON-LD scoring (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Verifies: T-272 @ 2892dcc68787f37bc5aa8a16993c0138d9ad8ad1
Independent check: none - independent verifier

## Goal

Verify one claim on one artifact: at `2892dcc68787f37bc5aa8a16993c0138d9ad8ad1`,
`geo_audit.py` scores JSON-LD by entity meaningfulness (not bare
presence), handles arrays and `@graph`, and labels the score heuristic -
with before/after evidence at the parent commit.

Procedure, fixed: (1) locate the JSON-LD scoring function and its call
in the audit run; (2) build four fixture HTML pages in the checkout temp
area - empty `{}` block, a real `@type` entity, a top-level array of
entities, a `@graph` list - and run the scorer on each, recording the
numeric scores; (3) confirm the empty block does not get full credit
and the entity/array/graph forms do; (4) confirm the heuristic label in
the emitted report; (5) mutation: weaken the meaningfulness check and
confirm the new tests fail; (6) baseline: same fixtures at the parent
commit show the old defect; (7) run the Checks.

## Acceptance criteria

- [ ] V-01: Empty JSON-LD object does NOT get full structured-data
  credit; meaningful entity gets credit - real fixtures, real output.
- [ ] V-02: Arrays and `@graph` collections are counted as meaningful
  schema, not just single dicts.
- [ ] V-03: Score/report explicitly labelled heuristic.
- [ ] V-04: `python -m unittest discover -s .agentsflower/tests -p
  "test_geo_audit.py"` passes on this checkout.
- [ ] V-05: Mutation check - revert the meaningful-entity logic
  temporarily and confirm the new tests FAIL on the empty-object case;
  restore and confirm green.
- [ ] V-06: Pre-fix baseline - at the parent commit, the empty-object
  fixture scores full credit (the defect); show before/after.
- [ ] V-07: `git diff --check` clean; the known environmental
  test_install.py failure is not a defect of this artifact.
- [ ] V-08: End-to-end - run the geo_audit report generation against a
  fixture site directory (or its own test harness) and inspect the
  emitted report: JSON-LD score reflects meaningfulness AND carries the
  heuristic label in the user-facing output.
- [ ] V-09: Graded ordering - three fixtures (empty JSON-LD, a partial
  or malformed-but-nonempty block, a real entity) score in the correct
  order (meaningful > partial > empty), proving the scale is not
  binary full-or-zero.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_geo_audit.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
