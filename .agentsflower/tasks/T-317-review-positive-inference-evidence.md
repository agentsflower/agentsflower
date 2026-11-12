# T-317: Review positive inference evidence (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-249 @ aa8ac6d67953e12656f96803caa1a2ab26e32180
Independent check: none - independent reviewer

## Goal

Independent code review of T-249's artifact at the exact SHA `8c116488a7135d21ae331bc9f74c8bee98c67b1a` in a
fresh detached checkout. This is REVIEW, not functional testing: read the
diff closely and judge scope fidelity, regression coverage quality, and
hidden behavior. Report findings; do not modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - every changed file is inside the task's
  Allowed list; nothing else changed.
- [ ] R-02: No weakened or deleted tests; new coverage asserts real
  behavior (not just shapes) for each acceptance criterion.
- [ ] R-03: The mechanism is correct for the stated defect - verified
  against the code/spec, not assumed; adjacent paths preserved.
- [ ] R-04: Error handling and classification preserved: failure shapes
  identical to before the change.
- [ ] R-05: No hidden behavior: no unrelated edits, no debug leftovers,
  no commented-out logic, no new network/destructive calls.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` -> pass (16 passed / 0 failed)
- `git diff --check` -> pass (rc 0; also clean on HEAD~1..HEAD)
Criteria:
- R-01: pass - `git diff HEAD~1..HEAD --stat`: only .agentsflower/tools/route.py (+5) and .agentsflower/tests/test_run_task.py (+48); both inside the task's Allowed files, nothing else changed
- R-02: pass - test diff is purely additive (Fake.raw literal-body mode, setUp reset, two new tests); no existing test weakened or deleted, 14 pre-existing tests still green; new tests assert real behavior, not shapes: subprocess rc 3, no "Traceback" in output, persisted .route.json status "failed" with an "HTTP 200" reason (test_http200_malformed_top_level_is_a_persisted_failure), and ask() driven through the injected opener for each malformed body plus the healthy one (test_ask_rejects_non_object_bodies_via_the_injected_opener); every T-254 criterion J-01..J-04 has direct coverage
- R-03: pass - verified in code: pre-change `d["answers"]` raised uncaught TypeError on list/null/string/number bodies (TypeError is not in the except tuple at route.py:335) and a generic KeyError-derived NoDecision on missing 'answers'; new checks at route.py:320-324 raise NoDecision, which is `class NoDecision(Exception)` (route.py:106), so it escapes both except clauses, skips the 429/529 retry loop untouched, and is caught at route.py:498 where rec is already {"status": "failed"} (route.py:473-475) -> persisted failed record, rc NO_DECISION=3; adjacent paths (retry/backoff, HTTPError mapping, timeout=30, healthy return, validate_answers) byte-identical
- R-04: pass - failure classification preserved: every malformed shape now lands on the same pre-existing NoDecision -> persisted status "failed" + diagnosable error + exit 3 path; shapes that already failed safely (dict missing 'answers' -> KeyError NoDecision; 'answers' non-dict -> validate_answers "carries no 'answers' object") still fail as persisted failed records, now with clearer reasons at an earlier layer; the only classification delta is crashes becoming failed records, which is the defect itself
- R-05: pass - 5-line production change, no unrelated edits, no debug prints, no commented-out logic, no new imports or network/destructive calls; tests exercise only the local 127.0.0.1 stand-in server and an injected opener
New defects (outside the task):
- none found
Cannot verify, needs:
- nothing; review performed on detached HEAD 8c116488a7135d21ae331bc9f74c8bee98c67b1a in the disposable checkout, worktree clean after the attempt
Proposed memory updates:
- none

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` -> pass (71 passed / 0 failed, 244s)
- `git diff --check` -> pass (rc 0 on the working tree; also clean on HEAD~1..HEAD)
Criteria:
- R-01: pass - `git show aa8ac6d --stat` lists exactly 6 files (.agentsflower/tools/run_task.py and tests test_run_task, test_launcher_lifecycle, test_power_guard, test_scenarios, test_worker_watchdog), every one inside T-249's Allowed files; split_args (do-not-touch), tick.py and state files untouched; nothing else changed. evidence: .agentsflower/tasks/.runtime/T-317.evidence/diff-stat.txt
- R-02: pass - no test deleted or weakened (the diff has no removed `def test_` line and no removed assert); three new tests assert real behavior: test_probe_answer_missing_shapes (empty/echo/help/no-answer/accept shapes), test_model_probe_needs_a_positive_answer_not_a_clean_exit (resource_check denies empty, prompt echo, full-argv echo, help text and noise with kind "denied" + "no positive answer"; "ok"/"OK."/stream-json/transcript -> modelProbe.result "ok"; nonzero exit and error payload still denied via their original classes), test_account_probe_needs_positive_evidence_not_a_clean_exit (built-in argv and AGENTFLOW_DEVIN_PROBE override; operator argv kept out of diagnostics); every exit-0 fake-CLI probe branch across all six files now prints an answer, and all touched files' tests re-ran green locally (71+8+8+13+18 passed, 1 platform-conditional skip). evidence: .agentsflower/tasks/.runtime/T-317.evidence/test-and-probe-results.txt
- R-03: pass - verified in code (run_task.py:1268-1406) and by direct calls: probe_answer_missing returns empty/echo/help/no-answer; the account probe (line 1349) passes answer_re=None so any substantive output counts, the model probe (line 1401) requires the requested ok/okay word via PROBE_ANSWER_RE; both new checks sit after the nonzero-exit and error-payload checks and before modelProbe.result "ok"; PROBE_TIMEOUT=45 / MODEL_PROBE_TIMEOUT=60 bounds and run_capture byte-identical. Noted residual edge: the account-probe echo strips only the argv join, so an echo that includes the exe name ("devin auth status") is accepted - outside the stated defect shapes, and backstopped by the mandatory model probe's answer-word check on any real launch
- R-04: pass - classification order and kinds preserved: unavailable (missing exe, unsupported probe), hold, denied (timeout, nonzero exit, error payload, and now no-positive-evidence) - all LaunchError kinds identical to before; the error-payload check still precedes the new check so an error payload never reads as evidence; both new tests re-execute nonzero and error-payload rows and assert the messages do NOT contain the new reason
- R-05: pass - production change is ~40 lines in one function plus doc comments and the MODEL_PROBE_PROMPT dedupe (same literal); scan of all added lines: no prints, breakpoints, commented-out logic, new imports, network or destructive calls. evidence: .agentsflower/tasks/.runtime/T-317.evidence/full-diff.patch
New defects (outside the task):
- Task File defect, not the artifact: the Goal names SHA 8c11648, which is T-254's commit ([T-254] fix: make malformed Jev HTTP 200 bodies a failed assessment), not T-249's. `Verifies:` and the disposable checkout correctly carry aa8ac6d, which is what this Result reviews; the Result block above was written against that wrong artifact (route.py/NoDecision) and is superseded by this one
Cannot verify, needs:
- nothing; reviewed detached HEAD aa8ac6d (the Verifies commit) in the disposable checkout; worktree clean after the attempt
Proposed memory updates:
- none
