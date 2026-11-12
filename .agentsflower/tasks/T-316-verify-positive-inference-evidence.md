# T-316: Verify positive inference evidence (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-249 @ aa8ac6d67953e12656f96803caa1a2ab26e32180
Independent check: none - independent verifier

## Goal

Independently verify T-249's artifact at the exact SHA `aa8ac6d67953e12656f96803caa1a2ab26e32180` in a fresh
detached checkout and session. T-249 made resource_check require positive answer-shaped evidence from both the built-in model probe (MODEL_PROBE_ARGS) and the account probe (PROBE_ARGS/AGENTFLOW_<TOOL>_PROBE): silent, self-echoing or help-text exit-0 output is denied.

Procedure, fixed: (1) read the changed code and its caller surface at
this SHA; (2) drive the changed behavior with real inputs proving the
fixed semantics; (3) check error/edge paths are unchanged; (4) run the
Checks; (5) mutation check - temporarily break the fix and confirm the
new tests fail, restore, confirm green; (6) pre-fix baseline - drive the
same inputs on the parent commit and show the defect reproduced there;
(7) exercise the real caller chain end-to-end, not only unit seams.

## Acceptance criteria

- [ ] V-01: Model probe - empty stdout, echoed prompt, argv mirror, or
  help/usage text at exit 0 is denied; a genuine answer is accepted.
- [ ] V-02: Account probe (PROBE_ARGS / AGENTFLOW_<TOOL>_PROBE) - the same
  positive-evidence rule applies without requiring a specific answer
  word; silent exit-0 is denied.
- [ ] V-03: Missing CLI, hold, nonzero exit, timeout and error-payload
  classifications are unchanged.
- [ ] V-04: Regression coverage executes nonzero cases for the model
  probe and the account probe reject/accept rows.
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

- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"`
- `git diff --check`

## Result
