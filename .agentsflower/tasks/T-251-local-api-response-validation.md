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
Resume: 9414e46369c1a2550f0190e2084e3268b4fb8883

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

- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err); ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad) <= {'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing'}); sys.exit(0 if ok else 1)"`  # full suite; tolerates only the two documented pre-existing defects
- `git diff --check`

## Result
Outcome: completed
Change: 9414e46369c1a2550f0190e2084e3268b4fb8883 on t-251-local-api-response-validation
Files:
- .agentsflower/tools/local_adapter.py - chat_completion now validates the HTTP 200 body: non-object JSON, truthy `error` payloads (Ollama string form, OpenAI object/string forms), missing/malformed message or choices, and non-string/empty content all return ok=False with a descriptive error; well-formed responses return ok=True with identical content extraction.
- .agentsflower/tests/test_local_adapter.py - added TestChatCompletionValidation (14 cases): success baselines for both shapes, error payloads, and malformed/empty-body variants; helpers _chat_model_info/_mock_http_response.
Checks:
- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],...)"` (full-suite check from ## Checks) -> pass, exit 0; suite ran clean in this attempt's run, the intermittent watchdog defect did not reproduce. Adapter file alone: `python -m unittest discover -s .agentsflower/tests -p test_local_adapter.py` -> 23 ran, OK.
- `git diff --check` -> pass
Criteria:
- V-01: pass - chat_completion returns ok=False on `{"error": "..."}` (Ollama) and `{"error": {"message": ...}}` / `{"error": "..."}` (OpenAI); tests test_ollama_error_payload_fails, test_openai_error_payload_fails, test_openai_error_string_payload_fails.
- V-02: pass - non-object body, missing/empty `message` (Ollama), missing/empty `choices`, choice without message, and empty-string content all return ok=False; covered by the malformed-body tests in TestChatCompletionValidation.
- V-03: pass - test_ollama_success_parses and test_openai_success_parses confirm identical content extraction and ok=True for well-formed responses; all pre-existing adapter tests still pass (23 tests in test_local_adapter.py).
- V-04: pass - evidence: .agentsflower/tests/test_local_adapter.py (TestChatCompletionValidation, 12 nonzero malformed-body and error cases executed and passing).
Found, not fixed:
- Known intermittent Windows defect (did not reproduce in this attempt's run): test_worker_watchdog...test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease can fail on this host without any T-251 change; the Checks command tolerates it; tracked by T-350 / T-351.
Proposed memory updates:
- none - the watchdog defect is already recorded in state/decisions.md (2026-11-13).
