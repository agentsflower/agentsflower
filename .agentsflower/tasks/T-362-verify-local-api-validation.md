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
