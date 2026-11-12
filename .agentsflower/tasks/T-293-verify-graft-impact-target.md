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
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_graft.py"` -> pass (13 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> fail (703 ran: 695 passed / 2 failed / 6 skipped); both failures unrelated to this artifact - see V-07 and "New defects"
- `git diff --check` -> pass (clean working tree; commit diff `git diff HEAD^ HEAD --check` also clean)
Criteria:
- V-01: pass - real subprocess argv captured via a stub graft CLI on PATH: `src/a.py` -> `[graft.cmd] --dir <rdir> callers src/a.py --depth all --json` and `src/b.py` -> `[...] callers src/b.py --depth all --json` - two distinct calls each carrying its own target - evidence: .agentsflower/tasks/.runtime/T-293.evidence
- V-02: pass - each result's target and data.query fields echo the requested file (target-scoped, not repo-wide); a symbol target still issues callers with --depth all --json - evidence: .agentsflower/tasks/.runtime/T-293.evidence
- V-03: pass - same classified failure shape on new and parent code: graft CLI rc=1 -> `{ok:false, exit_code:1, data:null, target:<t>, raw:<cli error>}`; missing graft -> identical `{ok:false, exit_code:1, raw:"[graft error] graft is not installed and npm is not found..."}` on both (same dir) - evidence: .agentsflower/tasks/.runtime/T-293.evidence
- V-04: pass - 13/13 tests pass on this checkout - evidence: .agentsflower/tasks/.runtime/T-293.evidence
- V-05: pass - mutation: dropping `target` from the argv line made exactly 3 tests fail - test_graft_impact_file_target_carries_target_in_argv, test_graft_impact_distinct_file_targets_distinct_calls, test_graft_impact_symbol; restored via `git checkout HEAD --`, suite green again, `git status` clean - evidence: .agentsflower/tasks/.runtime/T-293.evidence
- V-06: pass - parent commit 787f042 driven the same way (graft.py extracted via `git show HEAD^:`): `src/a.py` and `src/b.py` both produced the IDENTICAL argv `[--dir <rdir>, blast, --format, json]` with no file argument - the defect; after the fix the same two targets produce distinct `callers <file>` argvs (v01-argv-new.log) - evidence: .agentsflower/tasks/.runtime/T-293.evidence
- V-07: pass - the lone whole-suite failure is the documented environmental defect (temp fixtures sit inside the user-profile git work tree; reproduced identically on the unmodified base per the T-258 Result), not a defect of this artifact; git diff --check and the commit-range diff check are both clean - evidence: .agentsflower/tasks/.runtime/T-293.evidence
- V-08: pass - end-to-end through both real callers with the stub graft CLI capturing subprocess argv: the agentsflower cli graft-impact passthrough driven on a fixture file, and an in-process mcp_server graft_impact call on a second fixture file, both produced callers argv carrying the file target - the forwarded target reaches the subprocess argv end-to-end - evidence: .agentsflower/tasks/.runtime/T-293.evidence
New defects (outside the task):
- test_run_task.RunTaskTests.test_failed_attempt_captures_drafts_and_hands_over failed once inside the full suite: the fake-devin attempt was still `running` when wait_state("exited") polled - a timing flake under suite load; it passed on an isolated rerun (1 test, 4.5s, OK). It does not touch graft code (evidence: .agentsflower/tasks/.runtime/T-293.evidence)
Cannot verify, needs:
- nothing - all criteria checked on the detached checkout of 6f6b8057be6e458687dbe0d50b0f39631ff7e738 (HEAD matches `Verifies:`; tree clean at start and finish)
Proposed memory updates:
- known-issues candidate: test_run_task.test_failed_attempt_captures_drafts_and_hands_over can flake under load (wait_state poll races a still-running fake attempt); consider a longer poll or a retry marker if it recurs
