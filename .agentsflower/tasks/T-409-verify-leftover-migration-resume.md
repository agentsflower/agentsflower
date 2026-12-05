# T-409: Verify leftover migration resume (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-342 @ 0413685aef2e74b206104436c551393e1053b90f
Independent check: none - independent verifier

## Goal

Independently verify T-342's artifact at the exact SHA
`0413685aef2e74b206104436c551393e1053b90f` in a fresh
detached checkout and session. T-342 changed install.py so
a failed `legacy_flow.rmdir()` re-raises when the merge
left `.agentflow` empty (nothing to preserve -> abort and
let a re-run remove the remnant cleanly, instead of
fabricating an empty `.agentflow-migrated-leftover*`),
and added `rmdir_failing_on` injection plus three retry
tests in test_install.py.

Procedure, fixed: (1) read `git show
0413685aef2e74b206104436c551393e1053b90f` - install.py and
test_install.py only; (2) run test_install.py green; (3)
in a scratch project, drive an interrupted migration whose
merge empties `.agentflow` while rmdir fails - confirm the
run aborts, no empty leftover dir is created, and a clean
re-run converges (remnant gone, no leftover dirs); (4)
drive an interrupted migration whose remnant still holds
losers while rmdir fails - confirm the non-empty leftover
path (unique `.agentflow-migrated-leftover` name + note)
and loser preservation; (5) force two successive leftover
rename failures then a clean run - confirm exactly one
`.agentflow-migrated-leftover` exists and a committed
re-run creates no `-1` duplicate.

## Acceptance criteria

- [ ] V-01: Empty-remnant rmdir failure aborts; re-run
  converges with no fabricated leftover.
- [ ] V-02: Non-empty remnant rmdir failure keeps the
  leftover path; losers preserved, never deleted.
- [ ] V-03: Successive leftover-rename failures converge
  on exactly one leftover dir; committed re-run adds no
  `-N` duplicate.
- [ ] V-04: The three new tests use the pinned
  rmdir/rename injection points, not happy paths.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"` -> pass (39 passed / 0 failed in 32.9s; - evidence: .agentsflower/tasks/.runtime/T-409.evidence/T-409.check-unittest.txt)
- `git diff --check` -> pass (exit 0, no output; checked worktree clean at 0413685aef2e74b206104436c551393e1053b90f detached HEAD)
Criteria:
- V-01: pass - - evidence: .agentsflower/tasks/.runtime/T-409.evidence/T-409.drive-output.txt
- V-02: pass -
- V-03: pass -
- V-04: pass - - evidence: .agentsflower/tasks/.runtime/T-409.evidence/T-409.check-new-tests.txt
New defects (outside the task):
- none observed
Cannot verify, needs:
- nothing - all criteria checked at the pinned SHA in disposable scratch repositories
Proposed memory updates:
- none
