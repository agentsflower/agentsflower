# T-251: Local API response validation (F08c)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-249
Independent check: tester
Branch: t-251-local-api-response-validation
Worktree: E:/Projects/AgentFlow/worktrees/t-251-local-api-response-validation
Resume: none

## Goal

`local_adapter.py` treats HTTP 200 as success without validating the completion body: error payloads or invalid/empty completions must not become ok=True. Validate Ollama and OpenAI-compatible response shapes; genuine successes keep parsing.

## Read first

- `.agentsflower/tools/local_adapter.py` (HTTP request/response path)
- `.agentsflower/tests/test_local_adapter.py`

## Allowed files

- `.agentsflower/tools/local_adapter.py`
- `.agentsflower/tests/test_local_adapter.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] V-01: HTTP 200 with an error payload -> failure result, not ok=True.
- [ ] V-02: HTTP 200 with invalid/empty completion body -> failure result.
- [ ] V-03: Well-formed Ollama and OpenAI-compatible successes parse exactly as before.
- [ ] V-04: Regression coverage executes nonzero malformed-body cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: 9414e46369c1a2550f0190e2084e3268b4fb8883 on t-251-local-api-response-validation
Files:
- .agentsflower/tools/local_adapter.py - chat_completion now validates the HTTP 200 body: non-object JSON, truthy `error` payloads (Ollama string form, OpenAI object/string forms), missing/malformed message or choices, and non-string/empty content all return ok=False with a descriptive error; well-formed responses return ok=True with identical content extraction.
- .agentsflower/tests/test_local_adapter.py - added TestChatCompletionValidation (14 cases): success baselines for both shapes, error payloads, and malformed/empty-body variants; helpers _chat_model_info/_mock_http_response.
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> fail (741 ran / 1 failed / 6 skipped). The single failure is test_worker_watchdog.WorkerWatchdogTests.test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease ("managed descendant survived the watchdog") - a known intermittent host defect reproduced on a pristine baseline worktree of HEAD (no T-251 changes), already recorded in state/decisions.md 2026-11-13 and tracked by T-350/T-351. All 23 tests in test_local_adapter.py pass.
- `git diff --check` -> pass
Criteria:
- V-01: pass - chat_completion returns ok=False on `{"error": "..."}` (Ollama) and `{"error": {"message": ...}}` / `{"error": "..."}` (OpenAI); tests test_ollama_error_payload_fails, test_openai_error_payload_fails, test_openai_error_string_payload_fails.
- V-02: pass - non-object body, missing/empty `message` (Ollama), missing/empty `choices`, choice without message, and empty-string content all return ok=False; covered by 9 malformed-body tests in test_local_adapter.py.
- V-03: pass - test_ollama_success_parses and test_openai_success_parses confirm identical content extraction and ok=True for well-formed responses; all pre-existing adapter tests still pass.
- V-04: pass - evidence: .agentsflower/tests/test_local_adapter.py (TestChatCompletionValidation, 12 nonzero malformed-body/error cases executed and passing).
Found, not fixed:
- Pre-existing intermittent Windows defect: test_worker_watchdog...test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease fails on this host without any T-251 change; tracked by T-350 (diagnosis, in progress) / T-351 (fix, blocked).
Proposed memory updates:
- none - the watchdog defect is already recorded in state/decisions.md (2026-11-13).
