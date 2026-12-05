# T-250: CLI JSON error in Studio chat (F08b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-249
Independent check: tester
Branch: t-250-cli-json-error-studio-chat
Worktree: E:/Projects/AgentFlow/worktrees/t-250-cli-json-error-studio-chat
Resume: none

## Goal

`execute_chat_query` treats a worker CLI exiting 0 with a JSON error payload as success. Parse the CLI's JSON result: an `error`/failure field must surface as a chat error in history even when the process exit code is 0.

## Read first

- `.agentsflower/tools/studio.py` (`execute_chat_query` result handling)
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] J-01: CLI exit 0 + JSON error payload records an error in chat history.
- [ ] J-02: Genuine success payloads (and non-JSON output handling) unchanged.
- [ ] J-03: Malformed/empty CLI output falls into a defined error path, not silent success.
- [ ] J-04: Regression coverage executes nonzero error-payload cases.

## Checks

- `python -c "import re,subprocess,sys;r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True);err=r.stderr or '';bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err);ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad)<={'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing'});sys.exit(0 if ok else 1)"` (tolerates ONLY the two named known-bad tests: the residual watchdog escape and the dry-run fixture isolation defect tracked as T-369; any other failure or >2 fails the check)
- `git diff --check`

## Result
Outcome: completed
Change: e655728bcd2b2d81c039630f056e75bb21b9ff22 on t-250-cli-json-error-studio-chat
Files:
- .agentsflower/tools/studio.py - new `_chat_event_error`/`_chat_payload_error` between `_parse_chat_output` and `execute_chat_query`: on rc==0 the whole output and each `{...}` stream line are parsed for failure fields (`error` string/object, `type:"error"`, `type:"result"`+`subtype:"error_*"`, `ok:false`, `success:false`, `is_error:true`, `status:"error"/"failed"/"failure"`); a hit makes `execute_chat_query` return 502 {ok:false, error:<detail>} in the same envelope as the nonzero-exit path, so studio.js records an `error:true` item instead of a fake assistant reply. Empty output -> "returned no output"; `{`-shaped output that yields no parseable JSON event -> "returned malformed JSON output". Plain non-`{` text (and any non-`{` output for non-agy tools) skips detection entirely.
- .agentsflower/tests/test_studio.py - new TestStudioChatEngine tests test_chat_exit0_json_error_payload_is_an_error (whole-payload error field, is_error result, ok:false envelope, agy stream error event, explicit error event, empty output, truncated JSON, nonzero-exit error payload) and test_chat_exit0_success_and_text_payloads_unchanged (plain text, ok:true result, stream-json success).
Checks:
- `python -c "import re,subprocess,sys; ... unittest discover ..."` -> pass (exit 0); raw `python -m unittest discover -s .agentsflower/tests` on re-verification -> OK (805 run / 0 failed / 6 skipped). TestStudioChatEngine passes 9/9 including the two new T-250 tests. The previous attempt saw the documented test_run_task.py %TEMP%-fixture flake (test_dispatch_grant_becomes_the_worker_lease, PermissionError on registry.json); it did not recur.
- `git diff --check` -> pass
Criteria:
- J-01: pass - exit-0 JSON error payloads now hit the new `_chat_payload_error` check in `execute_chat_query` (.agentsflower/tools/studio.py) and return 502 {ok:false, error:<detail>}; the front-end then records an `error:true` assistant item in the thread history instead of persisting/showing a success reply - covered by test_chat_exit0_json_error_payload_is_an_error in .agentsflower/tests/test_studio.py
- J-02: pass - non-`{` output bypasses detection for all tools and agy text is only scanned per-line; success payloads (`ok:true`, `is_error:false`, stream-json success result) reach `_parse_chat_output` unchanged - covered by test_chat_exit0_success_and_text_payloads_unchanged plus the pre-existing dispatch tests
- J-03: pass - empty output returns 502 "devin returned no output"; `{`-leading output with no parseable JSON event returns 502 "returned malformed JSON output" - both defined error paths, asserted in the new test
- J-04: pass - the new regression test executes seven error-payload cases at exit 0 (single-payload devin shapes plus stream-json agy shapes) and one nonzero-exit error payload
Found, not fixed:
- Errored turns are never persisted into state/research/<id>.json (maybe_persist_research_turn runs only on the success path); the error lives in the in-session thread items only - the same for every pre-existing chat error path, unchanged by this task.
- The previous attempt's one full-suite error (test_dispatch_grant_becomes_the_worker_lease, PermissionError on a %TEMP% fixture registry.json) is the already-documented test_run_task.py temp-fixture flake; it did not recur on this attempt's full-suite rerun (805 tests OK).
Proposed memory updates:
- none - the flake recurrence is already covered by the existing known-issues entries.

