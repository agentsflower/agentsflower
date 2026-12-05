# T-410: Review leftover migration resume (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-342 @ 0413685aef2e74b206104436c551393e1053b90f
Independent check: none - independent reviewer

## Goal

Review-only verification of T-342's artifact at the exact
SHA `0413685aef2e74b206104436c551393e1053b90f` in a fresh
detached checkout and session. Do not modify anything.

Read `git show 0413685aef2e74b206104436c551393e1053b90f`
(install.py rmdir-failure branch + test_install.py
injection fixture and three retry tests) and check each:

- Branch correctness: the re-raise fires only when the
  merge emptied `.agentflow` (nothing to preserve); a
  non-empty remnant still takes the unique-name leftover
  path with its note.
- Convergence: no path can accumulate
  `.agentflow-migrated-leftover`, `-1`, `-2`... across
  successive interrupted runs.
- Preservation: parked/loser content under the remnant is
  never silently deleted by either branch.
- Tests: the three new tests inject at the real
  Path.rmdir/Path.rename call sites (rmdir and leftover
  rename windows), not broad happy paths; assertions match
  the claimed convergence.
- Scope: git show --stat names only the two allowed files.
- Honesty: spot-check two Result claims against the code
  (the empty-remnant re-raise and the no-`-N`-duplicate
  assertion).

## Acceptance criteria

- [ ] R-01: Empty vs non-empty remnant branches are
  correct and mutually exclusive.
- [ ] R-02: Leftover naming converges; no duplicate
  accumulation across retries.
- [ ] R-03: Loser/parked content is never silently deleted.
- [ ] R-04: Tests pin the real rmdir/rename failure
  windows.
- [ ] R-05: Diff scope is exactly two files; no Result
  claim contradicts the code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checked: T-342 @ 0413685aef2e74b206104436c551393e1053b90f in a detached checkout of the Verifies SHA; evidence files in .agentsflower/tasks/.runtime/T-410.evidence/
Checks:
- `git diff --check` -> pass (clean worktree diff; `git show --check 0413685` on the commit diff is also clean - evidence: T-410.git-diff-check.txt, T-410.git-show-check.txt)
Criteria:
- R-01: pass - on legacy_flow.rmdir OSError, the iterdir emptiness check re-raises only when the merge emptied .agentflow (nothing to preserve); the run aborts through plan.rollback plus raise, which restores only paths the plan itself recorded - the empty remnant survives and a re-run's migrating path removes it cleanly (test_interrupted_leftover_rmdir_empty_dir_aborts_and_recovers). A non-empty remnant still takes the unique-name leftover path with the unmigrated-leftover note. The branches partition on iterdir emptiness - mutually exclusive and total. - evidence: .agentsflower/tasks/.runtime/T-410.evidence/T-410.git-show-full.txt
- R-02: pass - same-volume Path.rename is atomic: an injected rename failure creates no leftover dir at all (asserted after two successive failures), and once the rename succeeds .agentflow is gone so later runs are not migrating and the leftover suffix loop cannot fire again - the glob assertion is exactly one leftover name after a committed re-run. Numbered suffixes remain reachable only for genuinely separate remnants, not for retries of one. - evidence: .agentsflower/tasks/.runtime/T-410.evidence/T-410.git-show-full.txt .agentsflower/tasks/.runtime/T-410.evidence/T-410.unittest-t342-tests.txt
- R-03: pass - neither branch deletes remnant content: the empty case re-raises (an empty dir loses nothing on the next run's rmdir), the non-empty case renames the whole remnant into the leftover so loser-parked and conflict-losing files ride inside it (asserted: leftover state/tasks.md keeps the stub content). plan.rollback unlinks only plan-written paths and rmdirs only plan-created dirs. - evidence: .agentsflower/tasks/.runtime/T-410.evidence/T-410.git-show-full.txt .agentsflower/tasks/.runtime/T-410.evidence/T-410.unittest-t342-tests.txt
- R-04: pass - rmdir_failing_on raises OSError only when path equals the repo .agentflow dir; of every rmdir call site (rollback new_dirs, merge-protected subdirs, legacy_flow) only the legacy_flow site matches. rename_failing_on matches src+dst; of every rename site (protected swaps, legacy-to-canonical, merge items, leftover) only the leftover site matches. Injections hit the real rmdir and leftover-rename windows, not happy paths; the 3 new tests all pass. - evidence: .agentsflower/tasks/.runtime/T-410.evidence/T-410.git-show-full.txt .agentsflower/tasks/.runtime/T-410.evidence/T-410.unittest-t342-tests.txt
- R-05: pass - the diff names only install.py (+3) and test_install.py (+97). Spot-checks against the checked Result: the empty-remnant re-raise claim matches the code verbatim; the no-duplicate claim matches the leftover glob name assertions; the claimed check result 852 passed and 6 skipped reproduced exactly in my rerun. - evidence: .agentsflower/tasks/.runtime/T-410.evidence/T-410.git-show-stat.txt .agentsflower/tasks/.runtime/T-410.evidence/T-410.unittest-full.txt
New defects (outside the task):
- none
Cannot verify, needs:
- none
Proposed memory updates:
- none
