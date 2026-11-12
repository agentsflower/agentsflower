# T-293: Verify graft impact target (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Verifies: T-258 @ 6f6b8057be6e458687dbe0d50b0f39631ff7e738
Independent check: none - independent verifier

## Goal

Independently verify T-258's artifact at the exact SHA
`6f6b8057be6e458687dbe0d50b0f39631ff7e738` in a fresh detached checkout
and session. T-258 fixed `graft_impact` (F12a): a path target previously
issued a bare repo-wide `blast` call with NO file argument - two
different files produced the same output. The target must reach the
graft call; the result must be about the named file.

Procedure, fixed: (1) read graft.py's `graft_impact` and its argv
construction at this SHA; (2) in the checkout, call graft_impact (or
the run_graft_cmd path it uses) with two different file targets and
capture the invoked argv (stub the graft CLI or log argv - per the
test's own approach) -> two DISTINCT argvs each carrying its target;
(3) a symbol target still produces `callers <symbol>`; (4) nonexistent
target/missing graft -> same classified failure shape as before;
(5) run the Checks.

## Acceptance criteria

- [ ] V-01: Two different file targets produce two distinct graft
  calls, each carrying its own target in argv - captured evidence.
- [ ] V-02: The returned result corresponds to the requested file
  (target-scoped, not repo-wide); symbol targets still use
  `callers <symbol>`.
- [ ] V-03: Error paths unchanged: nonexistent target, graft CLI error,
  missing graft -> same classified failure shape.
- [ ] V-04: `python -m unittest discover -s .agentsflower/tests -p
  "test_graft.py"` passes on this checkout.
- [ ] V-05: Mutation check - drop the target from the argv construction
  temporarily and confirm the new tests FAIL; restore and confirm
  green.
- [ ] V-06: Pre-fix baseline - at the parent commit, two different
  file targets produce the SAME repo-wide argv (the defect); show
  before/after.
- [ ] V-07: `git diff --check` clean; the known environmental
  test_install.py failure is not a defect of this artifact.
- [ ] V-08: Caller surface - drive graft_impact through its real caller
  (the `agentsflower graft` CLI entry or mcp_server's graft tool, per
  the code's own path) with a file target and confirm the forwarded
  target reaches the subprocess argv end-to-end.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_graft.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
