# T-330: Review idempotent pool registration (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-233 @ f2969e2703310c3e57fdf9be0df271024f7b726b
Independent check: none - independent reviewer

## Goal

Independent code review of T-233's artifact at the exact SHA `f2969e2703310c3e57fdf9be0df271024f7b726b`
in a fresh detached checkout. This is REVIEW, not functional testing: read
the diff closely and judge scope fidelity, regression coverage quality,
and hidden behavior. Report findings; do not modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - every changed file is inside the task's
  Allowed list; nothing else changed.
- [ ] R-02: No weakened or deleted tests; new coverage asserts real
  behavior (not just shapes) for each acceptance criterion.
- [ ] R-03: The mechanism is correct for the stated defect - verified
  against the code/spec, not assumed; identical-vs-conflicting
  comparison cannot misclassify; adjacent registration paths preserved.
- [ ] R-04: Error handling and classification preserved: refusal shapes
  and HTTP codes identical to before the change.
- [ ] R-05: No hidden behavior: no unrelated edits, no debug leftovers,
  no commented-out logic, no new network/destructive calls.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (132 passed / 0 failed, 110.6s, detached f2969e2 checkout) evidence: .agentsflower/tasks/.runtime/T-330.evidence/T-330.test_studio.log
- `git diff --check` -> pass (working tree clean; re-run on 96639b7..f2969e2 also clean)
Criteria:
- R-01: pass - f2969e2 changes exactly 2 files, both inside T-233's Allowed list: .agentsflower/tools/studio.py (+30/-12) and .agentsflower/tests/test_studio.py (+180/-0); single commit, nothing else. evidence: .agentsflower/tasks/.runtime/T-330.evidence/T-330.review-scope.txt
- R-02: pass - test file is additions only, nothing deleted or weakened. test_batch_register_pool_repeat_identical_is_idempotent asserts real behavior for T-233 R-01/R-02: same registered IDs, byte-equality of all T-* task+plan files and of tasks.md, runtime attempt file bytes, and "in progress" Status surviving replay (verified standalone, ok). test_batch_register_pool_mixed_replay_registers_only_new covers mixed replay (replayed file bytes unchanged, new T-203 file+row created). T-233 R-03/R-04 stay covered by the unchanged T-232 conflict test, re-run green with observed HTTP 400.
- R-03: pass - mechanism verified against the code: identity is ledger.header equality (everything above `## Result`, CRLF-normalized, trailing blanks stripped), so a byte-identical contract renders identically and matches; worker-appended Result sits outside the compared region, so replay preserves it; any header drift classifies as conflict. The check-all-then-write-all ordering keeps refusal atomic; ledger-row-without-file still conflicts; new-task and intra-payload-duplicate paths write/append exactly as before. Disclosed edges, both fail-safe/bookkeeping only: header identity also covers environment-derived fields (Planned tokens/cost, Worktree path), so an identical contract under drifted pricing/budget config is refused rather than silently kept; contracts differing only in non-rendered fields (e.g. `complexity` when the budget estimate coincides) classify identical and leave plan.json's stored value stale.
- R-04: pass - refusal dict shape unchanged (`ok`, `error`, `conflicts`, empty registered/files/plan_files/tasks); endpoint maps ok->200/400 unchanged; T-232 conflict test re-run shows the 400 refusal and post-refusal byte-equality of task file and ledger.
- R-05: pass - surgical diff: identical_to capture in the check loop, write-skip + file_ref swap + conditional row overwrite in the write loop, ledger_changed gate on ledger.save. No debug leftovers, no commented-out logic, no unrelated edits, no new network/destructive calls. The save-skip on pure replay also removes a full tasks.md rewrite, shrinking the stale-snapshot ledger-row-drop window noted in known-issues.
New defects (outside the task):
- none found
Cannot verify, needs:
- none
Proposed memory updates:
- register_task_pool identity = ledger.header(task file above `## Result`) equality: replay skips file/plan writes and ledger row overwrite and skips ledger.save entirely on pure replay; conflict refusal stays atomic (check-all before write-all). Minor: plan_files/plan_file still report the deterministic plan path for replays even though it is not rewritten.
