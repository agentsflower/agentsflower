# T-363: Review local API response validation (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-251 @ 9414e46369c1a2550f0190e2084e3268b4fb8883
Independent check: none - independent reviewer

## Goal

Review-only verification of T-251's artifact at the exact SHA
`9414e46369c1a2550f0190e2084e3268b4fb8883` in a fresh detached
checkout and session. Do not modify anything - review the change
for correctness, scope and honesty.

Read the diff `git show 9414e46369c1a2550f0190e2084e3268b4fb8883`
and judge mechanically:

- `chat_completion` in local_adapter.py: does the new validation
  cover exactly the named modes (non-object body, truthy error in
  Ollama string and OpenAI object/string forms, missing/malformed
  message/choices, non-string/empty content) with ok=False and a
  descriptive error - and no silent swallowing?
- Success path unchanged: well-formed Ollama `message.content` and
  OpenAI `choices[0].message.content` extraction identical to
  before; ok=True.
- Scope: the diff touches only the two allowed files; no behavior
  outside chat_completion's body validation changed.
- Tests: the new cases actually assert ok=False/ok=True and content
  equality (read the asserts); helpers are sane.
- Caller audit: find every caller of `chat_completion` and check
  whether any relied on the old behavior (accepting an HTTP-200
  error body as success) - name each caller and its assumption.
- Whether any Result claim is overstated vs the code.

## Acceptance criteria

- [ ] R-01: Every named failure mode maps to an ok=False branch
  with a descriptive error; no mode silently passes.
- [ ] R-02: Success extraction is byte-identical to pre-change
  behavior for both API shapes.
- [ ] R-03: Diff scope is exactly local_adapter.py +
  test_local_adapter.py.
- [ ] R-04: The new tests assert real behavior (not vacuous);
  error-payload and malformed-body cases nonzero.
- [ ] R-05: No Result claim contradicts the code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (exit 0; detached HEAD exactly at 9414e46369c1a2550f0190e2084e3268b4fb8883, clean tree)
Criteria:
- R-01: pass - every named failure mode returns ok=False with a descriptive error and none silently passes: non-object body ("Malformed response: body is not a JSON object"), truthy `error` in Ollama string form and OpenAI object/string forms ("Runtime returned error: ...", dict falls back to json.dumps when no .message), missing/malformed message/choices and non-string/empty content ("Invalid or empty completion in response"). Verified by code read, the 14 new tests and a direct edge probe (choices-as-dict, non-dict choice, null message, non-string content, error-dict-without-message all fail). evidence: .agentsflower/tasks/.runtime/T-363.evidence/T-363.git_show.txt .agentsflower/tasks/.runtime/T-363.evidence/T-363.edge_probe.txt
- R-02: pass - the only success return is unchanged `{"ok": True, "content": content, "raw": data}`; for well-formed bodies the extracted Ollama `message.content` and OpenAI `choices[0].message.content` values are identical to 9414e46^ (diff compared line by line); test_ollama_success_parses and test_openai_success_parses green. evidence: .agentsflower/tasks/.runtime/T-363.evidence/T-363.unittest_test_local_adapter.txt
- R-03: pass - `git show --stat`: exactly .agentsflower/tools/local_adapter.py (+17/-3) and .agentsflower/tests/test_local_adapter.py (+96); no other file or behavior touched. evidence: .agentsflower/tasks/.runtime/T-363.evidence/T-363.git_show.txt
- R-04: pass - TestChatCompletionValidation (14 cases) asserts real behavior: assertTrue/assertFalse on ok, assertEqual on extracted content, assertIn on error text; helpers _chat_model_info/_mock_http_response produce real request-shaped mocks. Module run at the reviewed SHA: 23/23 tests pass, incl. 3 error-payload and 9 malformed-body cases. evidence: .agentsflower/tasks/.runtime/T-363.evidence/T-363.unittest_test_local_adapter.txt
- R-05: pass - no Result claim of T-251 contradicts the code: "14 cases" counted exactly; "all 23 tests in test_local_adapter.py pass" reproduced (23/23 OK at 9414e46); the cited full-suite watchdog failure is recorded in .agentsflower/state/decisions.md dated 2026-11-13 and tracked by T-350/T-351 as claimed; the Change SHA matches the reviewed commit.
Caller audit:
- studio.py:3799 (chat dispatch, `ollama` tool branch): checks `res.get("ok")`, returns 502/504 with res["error"] on failure and uses res["raw"]/res["content"] on success. Assumes ok=True means a real completion; under the old code an HTTP-200 error body yielded ok=True with empty content and a 200 reply - now correctly surfaces as 502. No reliance on the old behavior.
- local_adapter.py main() `chat` subcommand: `res["ok"]` -> print content, exit 0; else print error, exit 1. Old behavior printed an empty line with exit 0 on an error body; now exits 1 with the runtime error. No reliance on the old behavior.
- failover.py imports local_adapter but calls only probe_all_runtimes and select_best_coding_model (lines 111, 114, 173, 194); never calls chat_completion. test_studio.py test_chat_dispatches_to_ollama_local_adapter patches chat_completion with a fake (test seam). cli.py:274 references the filename only. evidence: .agentsflower/tasks/.runtime/T-363.evidence/T-363.caller_grep.txt
New defects (outside the task):
- none introduced; one pre-change semantic preserved, not a regression: whitespace-only string content (e.g. "  ") still returns ok=True, identical to before - outside the named failure modes which cover non-string/empty content only.
Cannot verify, needs:
- nothing - review completed at the exact Verifies commit in a detached clean checkout.
Proposed memory updates:
- none.
