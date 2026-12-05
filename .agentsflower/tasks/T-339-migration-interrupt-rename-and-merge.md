# T-339: Migration retry-safety for rename + merge loop (F03b, decomposed)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-241
Independent check: tester
Branch: t-339-migration-interrupt-merge
Worktree: E:/Projects/AgentFlow/worktrees/t-339-migration-interrupt-merge
Resume: none

## Goal

Half of T-238's scope (decomposed because the combined unit assessed
Hard at 1.75). Make the first two interruptible migration steps
retry-safe in `.agentsflower/tools/install.py` (~line 455-475):

- Step 1: `legacy_flow.rename(canonical_flow)` - the atomic rename path
  taken when no `.agentsflower` exists yet.
- Step 2: the per-item merge loop `item.rename(dst)` - a failure mid-
  loop leaves some legacy items moved and some not.

For each step, install with an injected failure, observe partial state,
then re-run WITHOUT injection and assert convergence: identical final
tree to an uninterrupted run, no data loss, canonical-vs-legacy winners
preserved.

Injection mechanism, pinned: monkeypatch `Path.rename` (or the underlying
`os.rename`) in the fixture to raise on the Nth call or on a matching
path - no destructive filesystem tricks. Do NOT touch the
`_merge_protected`/`rmdir` internals except as needed for steps 1-2;
steps 3-4 belong to T-340.

## Read first

- `.agentsflower/tools/install.py` lines ~440-500 (migration block)
- `.agentsflower/tests/test_install.py` (T-237 migration fixtures)

## Allowed files

- `.agentsflower/tools/install.py`
- `.agentsflower/tests/test_install.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.
- `_merge_protected` body and the `rmdir`/leftover path - T-340 owns them.

## Acceptance criteria

- [ ] M-01: Failure at step 1 (rename) then re-run: converges; no partial
  state.
- [ ] M-05: Failure mid merge-loop (step 2, Nth item) then re-run:
  converges; all legacy items reach their correct destination; a
  populated legacy `state/`/`tasks/` is never silently lost.
- [ ] M-02: No path produces an empty ledger where a populated legacy
  ledger existed.
- [ ] M-03: Clean first-run and already-migrated re-run behavior
  unchanged.
- [ ] M-04: Regression coverage executes M-01 and M-05 via the pinned
  rename injection, not only happy paths.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: 1ae978a on t-339-migration-interrupt-merge
Files:
- .agentsflower/tools/install.py - a docs-less .agentflow remnant next to .agentsflower now reads as an interrupted migration (`migrating` uses `.agentflow` dir presence + existing canonical, `installed` accepts either layout's protocol doc); on resume the uncommitted-changes check looks at the canonical side and ignores the migration's own churn (untracked moved-in files, merge-protected swaps).
- .agentsflower/tests/test_install.py - new fixtures (make_repo, make_partial_canonical, tree_snapshot, rename_failing_on; repo= params) and three pinned-injection retry tests.
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (827 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- M-01: pass - test_interrupted_rename_retry_converges injects Path.rename failure on the wholesale rename, observes .agentflow intact and no .agentsflower, then a plain re-run's tree equals an uninterrupted run's in a reference repo.
- M-05: pass - test_interrupted_merge_loop_retry_converges injects failure on the last top-level item (.agentflow/tasks); before the fix the re-run stopped at the uncommitted-changes refusal and orphaned the remnant; now it resumes the merge and the tree matches the reference run (losers in .agentflow-migrated-leftover). test_interrupted_merge_loop_first_item_retry covers failure at the first item.
- M-02: pass - the resumed merge moves the populated legacy state/tasks.md and T-001 Task File into .agentsflower; only losing stubs land in the leftover (asserted in test).
- M-03: pass - test_clean_migration_renames_wholesale, test_partial_migration_*, test_second_install_refused_and_update_is_idempotent and the rest of the suite unchanged and green.
- M-04: pass - all three new tests drive the failure via the pinned monkeypatch of Path.rename (raise on a matching call), not happy paths.
Found, not fixed:
- Plain (non-update) install still ignores a docs-less .agentflow remnant (orphans it silently); pre-existing behavior, outside the update retry path - needs an Orchestrator decision on refusing vs merging.
- Interruptions inside _merge_protected (parked losers) and the rmdir/leftover rename are steps 3-4, owned by T-341/T-342.
- During a resumed merge the uncommitted-changes check skips .agentflow paths plus untracked and merge-protected canonical paths; a genuine uncommitted canonical edit under state/ + tasks/ next to a remnant is merged (content preserved) rather than refused.
Proposed memory updates:
- known-issues.md: an interrupted .agentflow -> .agentsflower merge left a docs-less remnant that made the --update re-run refuse on "uncommitted changes" and orphan real state/tasks - fixed by T-339 (resume detection + canonical-side check).
