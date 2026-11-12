# T-299: Verify positive inference evidence (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Verifies: T-249 @ d854280dcf4b7638d2596307add1eaab499670dd
Independent check: none - independent verifier

## Goal

Independently verify T-249's artifact at the exact SHA
`d854280dcf4b7638d2596307add1eaab499670dd` in a fresh detached checkout
and session. T-249 made `resource_check` (F08a) require a POSITIVE
probe response: empty stdout, echoed input, or help text with exit 0
no longer count as model access.

Procedure, fixed: (1) read `resource_check` and how the probe result
gates launch at this SHA; (2) in the checkout, drive it with a stubbed
probe executable/script (per the test's own injection) that exits 0
with empty stdout -> NOT ok; (3) stub printing the prompt back -> NOT
ok; (4) stub printing `--help`-style text -> NOT ok; (5) stub printing
a real response -> ok; (6) confirm existing failure classes (CLI
missing, auth error, timeout) still classify the same; (7) mutation:
revert the positive-evidence check, confirm new tests FAIL; (8)
baseline at the parent commit accepts the empty/echo stubs; (9) run
the Checks.

## Acceptance criteria

- [ ] V-01: Empty-stdout exit-0 probe -> not ok (diagnosable).
- [ ] V-02: Echoed-prompt or help-text exit-0 probe -> not ok.
- [ ] V-03: Genuine response probe -> ok; the check reports it.
- [ ] V-04: Existing failure classes unchanged; `python -m unittest
  discover -s .agentsflower/tests -p "test_run_task.py"` passes.
- [ ] V-05: Mutation check - dropping the evidence rule makes the new
  tests FAIL; restore and confirm green.
- [ ] V-06: Pre-fix baseline - at the parent commit the empty/echo
  stubs are accepted (the defect); before/after evidence.
- [ ] V-07: `git diff --check` clean; the known environmental
  test_install.py failure is not a defect of this artifact.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
