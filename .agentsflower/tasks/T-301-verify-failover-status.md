# T-301: Verify truthful failover status (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Verifies: T-255 @ 141fc5d84b9f7db0ab0e198dbb31d4e9091460ac
Independent check: none - independent verifier

## Goal

Independently verify T-255's artifact at the exact SHA
`141fc5d84b9f7db0ab0e198dbb31d4e9091460ac` in a fresh detached checkout
and session. T-255 made `get_failover_status` honest (F11a): cloud
tiers are no longer declared `online: True` unchecked; unknown,
missing and held states are distinguishable; the local tier still
reflects the real probe.

Procedure, fixed: (1) read `get_failover_status` at this SHA and how
tiers report state; (2) call it (or the failover CLI `status`) in the
checkout -> cloud tiers report unknown/unchecked or an evidence-based
state, NEVER asserted True without a check; (3) simulate/reason the
three states (unknown vs missing vs held) -> distinguishable in the
output; (4) the local tier still mirrors `local_adapter`'s probe;
(5) the `failover.py status` printer consumes the new shape;
(6) mutation: restore unconditional `online: True` -> new tests FAIL;
(7) baseline at the parent commit shows asserted-true cloud tiers;
(8) run the Checks.

## Acceptance criteria

- [ ] V-01: Cloud tier never reports `online: True` without a check
  or explicit basis; unchecked -> unknown/unchecked (or equivalent).
- [ ] V-02: Unknown, missing, and held/limited states are
  distinguishable in the status output.
- [ ] V-03: Local tier still reflects the real `local_adapter` probe;
  `status` command output consumable.
- [ ] V-04: `python -m unittest discover -s .agentsflower/tests -p
  "test_local_adapter.py"` passes.
- [ ] V-05: Mutation check - restoring unconditional True makes the
  new tests FAIL; restore and confirm green.
- [ ] V-06: Pre-fix baseline - at the parent commit cloud tiers report
  online without evidence (the defect); before/after.
- [ ] V-07: `git diff --check` clean; the known environmental
  test_install.py failure is not a defect of this artifact.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_local_adapter.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
