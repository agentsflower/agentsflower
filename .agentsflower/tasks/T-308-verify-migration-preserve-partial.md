# T-308: Verify migration preserve partial (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-237 @ b489378d97f8a19699965fe9d69990409f2e0f9e
Independent check: none - independent verifier

## Goal

Independently verify T-237's artifact at the exact SHA `b489378d97f8a19699965fe9d69990409f2e0f9e` in a fresh
detached checkout and session. T-237 made interrupted migration preserve populated project-owned state/ and tasks/ data when a partial .agentsflower/ exists beside .agentflow/ (richer/real file wins on merge-protected subtrees).

Procedure, fixed: (1) read the changed code and its caller surface at
this SHA; (2) drive the changed behavior with real inputs proving the
fixed semantics; (3) check error/edge paths are unchanged; (4) run the
Checks; (5) mutation check - temporarily break the fix and confirm the
new tests fail, restore, confirm green; (6) pre-fix baseline - drive the
same inputs on the parent commit and show the defect reproduced there;
(7) exercise the real caller chain end-to-end, not only unit seams.

## Acceptance criteria

- [ ] V-01: Fixture with populated legacy state/tasks plus partial
  canonical stubs: after install the real ledger rows and Task Files are
  active, not orphaned.
- [ ] V-02: When canonical state is richer it still wins (normal
  partial-migration regression).
- [ ] V-03: Clean migration (no .agentsflower) renames wholesale; fresh
  install unchanged.
- [ ] V-04: Regression coverage executes nonzero cases for the three
  scenarios above.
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

- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"` -> fail on this host only for the documented environmental case (25 passed / 1 failed: test_git_init_dry_run_creates_nothing; temp fixtures sit inside the C:\Users\Win10Pro git work tree); the identical run with TEMP/TMP redirected outside that tree passes 26/26
- `git diff --check` -> pass (exit 0; also clean across the checked commit's parent range)
Criteria:
- V-01: pass - independent fixture (committed .agentflow holding a real ledger row, real state files and a Task File; partial .agentsflower holding only install stubs plus a small canonical Task File): after the migration the real ledger row, decisions, session-log and the real Task File are active under .agentsflower and only the losing stubs land in the leftover dir - evidence: .agentsflower/tasks/.runtime/T-308.evidence/T-308.drive-head.log, .agentsflower/tasks/.runtime/T-308.evidence/T-308.before-after.txt
- V-02: pass - a bigger non-stub canonical ledger stays active while a bigger legacy session-log beats a smaller non-stub canonical file; both losers are preserved in the leftover dir - evidence: .agentsflower/tasks/.runtime/T-308.evidence/T-308.drive-head.log
- V-03: pass - with no .agentsflower present the legacy dir is renamed wholesale (real content moves along, zero leftover dirs), and a fresh install writes plain stubs with no legacy dir - evidence: .agentsflower/tasks/.runtime/T-308.evidence/T-308.drive-head.log, .agentsflower/tasks/.runtime/T-308.evidence/T-308.check-testinstall-clean-temp.log
- V-04: pass - the test file grew 23 to 26 tests; the three new tests run real install() calls on nonzero committed fixtures and passed in the suite run and standalone - evidence: .agentsflower/tasks/.runtime/T-308.evidence/T-308.check-testinstall-clean-temp.log, .agentsflower/tasks/.runtime/T-308.evidence/T-308.mutation-restored.log
- V-90: pass - mutation (removed the merge-protected routing, restoring the pre-fix loop) made the stub win again: the M-01 test fails on the ledger assertion and the M-02 test on the session-log assertion while M-03 stays green; after restore all three pass and the worktree is clean - evidence: .agentsflower/tasks/.runtime/T-308.evidence/T-308.mutation.log, .agentsflower/tasks/.runtime/T-308.evidence/T-308.mutation-restored.log
- V-91: pass - the parent commit's tree (787f042, confirmed to contain no merge-protected code) driven with byte-identical fixtures reproduces the defect: the stub stays active and the real ledger row lands in the leftover, 11 of the driver's assertions fail there versus 0 at the checked SHA; clean migration and refusals behave identically, so the delta is the fix - evidence: .agentsflower/tasks/.runtime/T-308.evidence/T-308.drive-parent.log, .agentsflower/tasks/.runtime/T-308.evidence/T-308.before-after.txt
- V-92: pass - `git diff --check` exits 0 verbatim and across 787f042..b489378; the single default-TEMP suite failure is reproduced identically on the unmodified parent tree, so it is the documented environmental case and not a defect of this artifact - evidence: .agentsflower/tasks/.runtime/T-308.evidence/T-308.check-testinstall-default-temp.log, .agentsflower/tasks/.runtime/T-308.evidence/T-308.env-failure-parent.log, .agentsflower/tasks/.runtime/T-308.evidence/T-308.check-testinstall-clean-temp.log
- V-93: pass - drove the change through the real entry point (python install.py <target> --update): the plan output shows the migrate action and the leftover note, and the resulting on-disk state of the fixture confirms the fixed semantics reach the caller - evidence: .agentsflower/tasks/.runtime/T-308.evidence/T-308.drive-head.log
New defects (outside the task):
- Same defect class, outside the pinned scope: project-owned docs/ stubs (project-rules.md, project-plan.md, model-options.json) are not merge-protected, so a partial canonical holding a docs stub still silently beats the real legacy file - demonstrated in scenario_edge of the drive log where the real legacy project-rules.md lands in the leftover. Possible follow-up task, not a regression of this artifact.
- Cosmetic: the leftover note "(canonical files won)" now also prints when legacy files won the protected merge - pre-existing message, mildly misleading.
Cannot verify, needs:
- nothing - all criteria checked.
Proposed memory updates:
- known-issues.md: test_git_init_dry_run_creates_nothing (and any test assuming a repo-free temp dir) fails when the temp dir sits inside an enclosing git work tree - on this host C:\Users\Win10Pro is a git repo; rerun with TEMP/TMP outside it or make the fixture independent of ambient git state. Matches the developer's own proposal; reproduced here on the unmodified parent tree.
