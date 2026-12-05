# T-T-386: Review failover consumes shared candidate source (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-355 @ d563328a51b906c73b246ab8ec367fc23026933d
Independent check: none - independent reviewer

## Goal

Review-only verification of T-355's artifact at the exact SHA
`d563328a51b906c73b246ab8ec367fc23026933d` in a fresh detached checkout and session. Do not modify
anything.

Read `git show d563328a51b906c73b246ab8ec367fc23026933d` and judge:

- Source unification: resolve_failover_candidate consumes
  route.shared_failover_candidates(route._config()); the failed
  <tool, model> pair is skipped; usable_locally=False entries
  never surface; 'wait' honestly reports option/state/reason/
  held_until plus the excluded map and failed-marker.
- Shim honesty: FAILOVER_TIERS is referenced only by
  get_failover_status/the status printer and documented as a
  display shim; local zero-cost remains the emergency fallback.
- Test rewrite: the two TestFailoverProtocol failover assertions
  now compute expected candidates from the shared result (no
  stale static-table expectation remains); everything outside
  that class's failover assertions is byte-identical;
  test_transfer_session_context untouched.
- Scope: failover.py + test_failover.py + test_local_adapter.py
  (TestFailoverProtocol failover assertions only).
- Honesty: every Result claim matches the code.
## Acceptance criteria

- [ ] R-01: Single selection source; failed-pair and
  unusable-locally skips verified in code.
- [ ] R-02: 'wait' reporting mirrors the shared result verbatim.
- [ ] R-03: FAILOVER_TIERS is display-only; local fallback intact.
- [ ] R-04: Rewritten assertions derive expectations from the
  shared result; unrelated code untouched.
- [ ] R-05: Diff scope is the three allowed files; no Result
  claim contradicts the code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (clean on the detached HEAD; `git show d563328a --check` also reports no whitespace errors in the commit's own diff)
Criteria:
- R-01: pass - resolve_failover_candidate (failover.py:173-197) defaults cfg to route._config() (NoDecision -> {}), calls route.shared_failover_candidates once as the only selection source, and its single loop skips `_is_failed(c)` and `not c["usable_locally"]` before returning the first shared-order candidate; usable_locally=False covers both 'missing' (no executable) and 'held' (route.py:284-292) - evidence: .agentsflower/tasks/.runtime/T-386.evidence/T-386.review-static.txt, .agentsflower/tasks/.runtime/T-386.evidence/T-386.review-real-catalog.txt
- R-02: pass - the 'wait' branch (failover.py:211-222) copies option/tool/model/state/reason/held_until verbatim from each shared candidate, marks the failed pair with `failed: True`, and passes `excluded` through untouched; test_wait_reports_routing_states_identically asserts field-for-field equality against a fresh shared_failover_candidates call and passes - evidence: .agentsflower/tasks/.runtime/T-386.evidence/T-386.review-tests.txt
- R-03: pass - FAILOVER_TIERS is referenced only at failover.py:126 inside get_failover_status (status display); the comment at failover.py:33-36 documents it as a display shim, not a selection source; the local zero-cost emergency fallback is intact (failover.py:200-209) and test_local_fallback_when_cloud_is_exhausted passes - evidence: .agentsflower/tasks/.runtime/T-386.evidence/T-386.review-static.txt, .agentsflower/tasks/.runtime/T-386.evidence/T-386.review-tests.txt
- R-04: pass - both rewritten TestFailoverProtocol tests compute expectations live via `_first_usable(route.shared_failover_candidates(route._config()))` with no static-table expectation; the test_local_adapter.py diff has exactly two hunks (imports, the failover assertions) and test_transfer_session_context_preserves_and_annotates appears only as unchanged context - evidence: .agentsflower/tasks/.runtime/T-386.evidence/T-386.review-static.txt (git show hunks), .agentsflower/tasks/.runtime/T-386.evidence/T-386.review-tests.txt (23 of 23 pass)
- R-05: pass - `git show --name-only` lists exactly failover.py, test_failover.py, test_local_adapter.py; every Result claim verified: 8 new TestSharedFailoverResolution tests exist (14/14 in the file green), the real-catalog results reproduce the claimed devin-claude-sonnet-5.5/claude-sonnet-5-5-high and devin-swe-2/swe-2-high under the same devin-only fixture, and the returned `"effort": None` is the shared result's own honest value (resolve_requirement returns None when model_by_effort encodes the effort) - evidence: .agentsflower/tasks/.runtime/T-386.evidence/T-386.review-real-catalog.txt, .agentsflower/tasks/.runtime/T-386.evidence/T-386.review-tests.txt
New defects (outside the task):
- Whole-suite rerun at this SHA: 811 ran / 1 failure / 6 skipped - test_run_task.test_resume_sha_keeps_drafts_bad_sha_refuses_and_start_fresh_resets ("attempt did not reach 'error'"). It passes in isolation (2.5s) and matches the timing-flake class T-297 already documented for this file under Windows suite load; the changed files cannot cause it.
- Cosmetic docstring staleness: failover.py's module docstring still describes the static "Tier 2: Secondary Cloud (Codex GPT-6.1...)" selection architecture; harmless now that the table is display-only, but it no longer describes how candidates are chosen.
Proposed memory updates:
- known-issues: on 2026-11-14 during T-386 review, test_run_task.RunTaskTests.test_resume_sha_keeps_drafts_bad_sha_refuses_and_start_fresh_resets flaked under whole-suite load on Windows ("attempt did not reach 'error'"; green in isolation) - extends the T-297 note that this file's launcher tests are timing-sensitive under load.
