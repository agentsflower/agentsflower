# T-414: Review selected-file scope (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-244 @ 8b51005611575b8a4272156d3963ee00793e3e5e
Independent check: none - independent reviewer

## Goal

Review-only verification of T-244's artifact at the exact
SHA `8b51005611575b8a4272156d3963ee00793e3e5e` in a fresh
detached checkout and session. Do not modify anything.

Read `git show 8b51005611575b8a4272156d3963ee00793e3e5e`
(studio.py blast-radius/scoping changes + three
test_studio.py tests) and check each item:

- Fabrication removal: confirm both default-injection
  paths are gone - the `unresolved` reporting in
  compute_conversation_blast_radius and the studio.py
  graft probe seed - and no other consumer re-fabricates
  studio.py/test_studio.py downstream.
- Marker correctness: confirm the generated contract
  actually writes scope_uncertain, unresolved_files and
  the File scope UNCERTAIN criterion for unresolvable
  selections, while keeping the literal token in
  allowed_files.
- Regressions: confirm resolved-selection mapping
  (existing-file, basename-index, known-artifact, loose
  extension paths) is untouched.
- Tests: confirm the three new tests drive the real
  synthesize path with two nonzero negative cases.
- Scope: git show --stat names only the two allowed files.
- Honesty: spot-check the Result claims against the code
  (both injection removals, the marker trio, the pre-fix
  negative-case failure claim).

## Acceptance criteria

- [ ] R-01: No residual default-fabrication path on the
  synthesize scope resolution.
- [ ] R-02: Uncertainty markers written correctly;
  literal tokens preserved.
- [ ] R-03: Resolved-selection mapping unchanged.
- [ ] R-04: Tests exercise the real path including
  negative cases.
- [ ] R-05: Diff scope is exactly two files; no Result
  claim contradicts the code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (exit 0 on worktree and on commit diff 8b51005611575b8a4272156d3963ee00793e3e5e^..8b51005611575b8a4272156d3963ee00793e3e5e; - evidence: .agentsflower/tasks/.runtime/T-414.evidence/T-414.attempt2-git-diff-check.txt
Criteria:
- R-01: pass - removes both default-fabrication paths on the synthesize path: discussion blast now passes fallback_defaults=False (studio.py:978) and the graft probe seed `targets[:1] if targets else ["studio.py"]` became `targets[:1]` (studio.py:611); repo-wide grep finds exactly two compute_conversation_blast_radius callers, both in synthesize_tasks_from_chat, both fallback_defaults=False (studio.py:978,985); register_task_pool writes `allowed` verbatim (studio.py:1135), no downstream re-fabrication. Reproduced on the pre-T-244 parent tree in a temp copy: new negative tests fail with fabricated ['.agentsflower/tools/studio.py','.agentsflower/tests/test_studio.py'] . Note (not a defect): the fallback_defaults mechanism itself remains (param default True studio.py:550, injection studio.py:632-635) but is unreachable from the synthesize path - evidence: .agentsflower/tasks/.runtime/T-414.evidence/T-414.attempt2-prefix-newtests-on-parent.log
- R-02: pass - file tokens land in `unresolved` (studio.py:592-593) and are reported in the blast dict (studio.py:641); synthesize tracks unresolved_seen across blast + per-item blast (studio.py:979,987), appends unresolved literals to item_files (studio.py:988) so they stay literal in allowed/allowed_files/blast_radius (studio.py:1047-1049); scope_uncertain = unresolved or empty item_files or synthetic_discussion (studio.py:990) with a `C-NN: File scope UNCERTAIN (...); confirm Allowed files before dispatch` criterion (studio.py:1016-1027) and scope_uncertain/unresolved_files fields written to the contract (studio.py:1050-1051). Asserted by the new negative tests; verified live on the parent tree where the markers are absent
- R-03: pass - branches are unchanged context lines in the diff: existing-file (studio.py:580-583), basename-index (584-586), known-artifact + loose-extension (587-589); the only addition is the else collecting unresolved tokens. Full suite passes unchanged: 870 tests, OK, skipped=6 - evidence: .agentsflower/tasks/.runtime/T-414.evidence/T-414.attempt2-full-suite-tail.txt
- R-04: pass - five new tests POST the real /api/task/synthesize endpoint which calls synthesize_tasks_from_chat (studio.py:4416-4421); cases = resolved-selection (gate.py/ledger.py -> .agentsflower/tools paths, no UNCERTAIN) plus four nonzero negative cases (unresolvable web/billing_daemon.py kept literal + markers, unscoped discussion -> allowed_files [] + markers, companion task carrying the marker, empty-body synthetic scope marked uncertain). Graft is patched only at the external boundary (graft_blast_radius -> []), not the synthesize logic. On pre-T-244 parent code 4 of the 5 new tests fail with the claimed fabrication; the two attempt-2 tests also fail on the attempt-1 commit 23d8dd0d exactly as T-244's Result claims (companion scope_uncertain=false with literal in allowed_files; empty-body confident studio.py scope) . Note: this task's Goal text still says "three test_studio.py tests" - stale from T-414 attempt 1, which reviewed the earlier SHA 23d8dd0d; the reviewed commit adds five tests (plus 126 minus 0 in test_studio.py, plus 28 minus 4 in studio.py) - evidence: .agentsflower/tasks/.runtime/T-414.evidence/T-414.attempt2-newtests-on-attempt1-code.log
- R-05: pass - show --stat` names only .agentsflower/tools/studio.py and .agentsflower/tests/test_studio.py, both inside T-244 Allowed files . T-244 Result claims spot-checked: both injection removals true (R-01), marker trio incl. per-task propagation via unresolved_seen true (R-02), pre-fix negative-case failure claim reproduced on both the parent SHA and the attempt-1 SHA (R-04), suite count 870 passed and 0 failed / 6 skipped matches the full discover run executed in this review checkout - evidence: .agentsflower/tasks/.runtime/T-414.evidence/T-414.attempt2-git-show-stat.txt
New defects (outside the task):
- none observed
Cannot verify, needs:
- nothing; all criteria checked with evidence. Attempt 1's prior Result body in this file reviewed SHA 23d8dd0d (per its attempt baseline) and is superseded by this Result for the current Verifies SHA 8b510056.
Proposed memory updates:
- none
