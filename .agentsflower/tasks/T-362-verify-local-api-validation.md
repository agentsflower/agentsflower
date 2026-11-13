# T-362: Verify local API response validation (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-251 @ 9414e46369c1a2550f0190e2084e3268b4fb8883
Independent check: none - independent verifier

## Goal

Independently verify T-251's artifact at the exact SHA
`9414e46369c1a2550f0190e2084e3268b4fb8883` in a fresh detached
checkout and session. T-251 made `chat_completion` in
`.agentsflower/tools/local_adapter.py` validate HTTP-200 bodies:
non-object JSON, truthy `error` payloads (Ollama string form,
OpenAI object/string forms), missing/malformed `message`/`choices`,
and empty content all return ok=False with a descriptive error;
well-formed responses keep ok=True and identical content
extraction. It added `TestChatCompletionValidation` (14 cases) in
`.agentsflower/tests/test_local_adapter.py`.

Procedure, fixed: (1) read the diff and the Result's claims; (2)
read the validation code and confirm each named failure mode maps
to an ok=False branch; (3) run the adapter tests; (4) confirm
well-formed Ollama and OpenAI success shapes still extract content
identically (regression check); (5) spot-check that an error
payload and a malformed body actually fail, by reading the test
asserts; (6) LIVE negative check: run a throwaway python snippet
that monkeypatches the HTTP layer to feed `chat_completion` a
`{"error": "boom"}` body and an empty-content body, capturing the
returned ok flag and error text into your evidence dir - confirm
ok=False at runtime, not just in tests.

Known-context note: the full unittest suite has a PRE-EXISTING
intermittent failure on this host
(`test_worker_watchdog...test_watchdog_enforces_the_persisted_deadline`;
fix tracked under T-351). If your Checks run hits it, report it
honestly as pre-existing; your verdict weighs the criteria, not
the suite.

## Acceptance criteria

- [ ] V-01: Truthy `error` payloads fail: `{"error": "..."}`
  (Ollama) and `{"error": {"message": ...}}` / `{"error": "..."}`
  (OpenAI) return ok=False.
- [ ] V-02: Non-object body, missing/empty `message` (Ollama),
  missing/empty `choices`, choice without message, and
  empty-string content return ok=False.
- [ ] V-03: Well-formed Ollama and OpenAI responses still return
  ok=True with identical content extraction - all pre-existing
  adapter tests pass.
- [ ] V-04: Coverage exists - the new test class executes the
  malformed/error cases (nonzero count, real asserts).

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_local_adapter.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_local_adapter.py"` -> pass (23 ran / 0 failed; evidence: .agentsflower/tasks/.runtime/T-362.evidence/T-362.check-unittest-adapter.txt)
- `git diff --check` -> pass (exit 0, clean at detached HEAD 9414e46369c1a2550f0190e2084e3268b4fb8883)
Criteria:
- V-01: pass - local_adapter.py:232-236 returns ok=False for any truthy `error` (string and OpenAI object form, `.get("message")` fallback to json.dumps). Confirmed by tests test_ollama_error_payload_fails, test_openai_error_payload_fails, test_openai_error_string_payload_fails, and live: `{"error": "boom"}` -> ok=False "Runtime returned error: boom" (evidence: .agentsflower/tasks/.runtime/T-362.evidence/T-362.live-negative-check.txt).
- V-02: pass - non-object body (line 230), missing/non-dict `message` (Ollama), missing/empty `choices`, non-dict choice or choice without message (lines 240-243), and non-string/empty content (line 244) all return ok=False; 9 malformed-body tests pass plus live empty-content and empty-choices runs returned ok=False "Invalid or empty completion in response".
- V-03: pass - well-formed Ollama and OpenAI bodies return ok=True with identical extraction ("hi there" in live run; test_ollama_success_parses/test_openai_success_parses assert exact content); all 9 pre-existing adapter tests (TestLocalAdapter, TestFailoverProtocol) still pass.
- V-04: pass - TestChatCompletionValidation executes 14 cases (2 success baselines, 3 error-payload, 9 malformed-body), all with real assertFalse/assertEqual asserts; ran green in the Checks output above.
New defects (outside the task):
- none observed; the known intermittent test_worker_watchdog failure did not occur because the Checks run is scoped to test_local_adapter.py.
Cannot verify, needs:
- nothing.
Proposed memory updates:
- none.
