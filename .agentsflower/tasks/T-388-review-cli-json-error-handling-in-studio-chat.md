# T-T-388: Review CLI JSON error handling in Studio chat (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-250 @ e655728bcd2b2d81c039630f056e75bb21b9ff22
Independent check: none - independent reviewer

## Goal

Review-only verification of T-250's artifact at the exact
SHA `e655728bcd2b2d81c039630f056e75bb21b9ff22` in a fresh
detached checkout and session. Do not modify anything.

Read `git show e655728bcd2b2d81c039630f056e75bb21b9ff22` and
judge:

- Detection coverage: `_chat_event_error`/`_chat_payload_error`
  inspect the whole output and each `{...}` line for every
  claimed failure field; a hit short-circuits to the 502
  envelope identical in shape to the nonzero-exit path.
- Bypass correctness: non-`{` output (and non-`{` output for
  non-agy tools) skips detection; agy scanning is per-line only;
  success payloads reach _parse_chat_output unchanged.
- Defined errors: empty output and `{`-leading-but-unparseable
  output map to their distinct error strings.
- Tests: the two new TestStudioChatEngine tests exercise the
  claimed case matrix with nonzero assertions; no pre-existing
  chat test changed.
- Scope: studio.py + test_studio.py only.
- Honesty: every Result claim matches the code, incl. the
  non-persistence disclosure.
## Acceptance criteria

- [ ] R-01: Every claimed failure field is detected at exit 0
  and produces the nonzero-path-envelope 502.
- [ ] R-02: Success/text payloads and non-`{` output bypass
  correctly.
- [ ] R-03: Empty and malformed-`{` outputs map to the defined
  error strings.
- [ ] R-04: Tests cover the claimed matrix; unrelated tests
  untouched.
- [ ] R-05: Diff scope is the two allowed files; no Result claim
  contradicts the code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (exit 0, detached worktree clean; the committed diff itself, `git diff e655728^ e655728 --check`, also exit 0)
Criteria:
- R-01: pass - direct probe of _chat_payload_error matched 21 of 21 cases covering every claimed failure field at exit 0 (error string/object incl. msg and bare dict fallback, type:"error", type:"result"+subtype:"error_*", ok:false, success:false, is_error:true, status:"error"/"failed"/"failure"); _chat_event_error checks the whole payload (when brace-leading) and every brace line; a hit returns the identical 502 envelope {ok:false, error:first-line[:240], tool, model} as the rc!=0 path (studio.py lines ~3930-3950); HTTP-level evidence: TestStudioChatEngine 9 of 9 OK including test_chat_exit0_json_error_payload_is_an_error asserting 502+ok:false+error text per case. evidence: .agentsflower/tasks/.runtime/T-388.evidence/T-388.probe_output.txt
- R-02: pass - non-brace output for non-agy tools returns "" before any scanning (devin output with a warn line then an error-json line yields "" - claimed early-return behavior); agy brace-lines are scanned per-line regardless of leading character (same shape yields "mid-stream"); success payloads reach _parse_chat_output with out unmodified and return 200 with reply (test_chat_exit0_success_and_text_payloads_unchanged: plain text, ok:true result, stream-json success all 200). evidence: .agentsflower/tasks/.runtime/T-388.evidence/T-388.probe_output.txt
- R-03: pass - empty and whitespace-only output yields "devin returned no output"; brace-leading-but-unparseable yields "devin returned malformed JSON output" (devin) and "agy returned malformed JSON output" (agy); two distinct defined error strings, both asserted by the new test. evidence: .agentsflower/tasks/.runtime/T-388.evidence/T-388.probe_output.txt
- R-04: pass - the test-file change is purely additive (numstat 117 added, 0 removed - no pre-existing test altered); the two new tests exercise the claimed matrix (7 exit-0 error-path cases + 1 nonzero-exit case + 3 success cases, all with assertEqual and assertIn); the focused TestStudioChatEngine verbose run gave 9 tests OK and the full-suite command gave exit 0, 805 tests, skipped=6, reproducing the Result claim exactly. evidence: .agentsflower/tasks/.runtime/T-388.evidence/T-388.commit_diff.txt, .agentsflower/tasks/.runtime/T-388.evidence/T-388.full_suite.txt
- R-05: pass - changed-files list contains only .agentsflower/tools/studio.py and .agentsflower/tests/test_studio.py; every Result claim verified against the code: identical 502 envelope to the nonzero path, the error:true assistant item in the front end (studio.js lines ~3195-3204) on non-ok responses, the non-persistence disclosure matches maybe_persist_research_turn running only on the success path, and the suite figures (805 pass, 0 fail, 6 skip) reproduced. Minor wording note, not a contradiction: "agy text is only scanned per-line" - the code also attempts a whole-output parse for brace-leading agy output, which is exactly what produces the claimed malformed-JSON error path; all behavioral claims hold. evidence: .agentsflower/tasks/.runtime/T-388.evidence/T-388.changed_files.txt
New defects (outside the task):
- none observed
Cannot verify, needs:
- nothing - review performed in the detached checkout at exactly e655728bcd2b2d81c039630f056e75bb21b9ff22; worktree left clean (git status empty after all runs)
Proposed memory updates:
- none
