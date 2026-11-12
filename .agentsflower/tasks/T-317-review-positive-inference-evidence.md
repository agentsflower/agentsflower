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
