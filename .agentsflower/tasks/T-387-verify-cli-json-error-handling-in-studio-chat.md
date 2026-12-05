# T-T-387: Verify CLI JSON error handling in Studio chat (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-250 @ e655728bcd2b2d81c039630f056e75bb21b9ff22
Independent check: none - independent verifier

## Goal

Independently verify T-250's artifact at the exact SHA
`e655728bcd2b2d81c039630f056e75bb21b9ff22` in a fresh detached
checkout and session. T-250 added `_chat_event_error`/
`_chat_payload_error` in studio.py between `_parse_chat_output`
and `execute_chat_query`: on rc==0 the whole output and each
`{...}` stream line are parsed for failure fields (error,
type:"error", type:"result"+subtype:"error_*", ok:false,
success:false, is_error:true, status:"error"/"failed"/"failure")
and a hit returns 502 {ok:false, error:<detail>} so the front
end records an error:true item instead of a fake assistant
reply. Empty output and unparseable `{`-leading output get
defined error strings; plain non-`{` text bypasses detection.

Procedure, fixed: (1) read the diff and Result; (2) run
`python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`;
(3) write one short scratch driver (~60 lines, same pattern as
the T-385 driver at
.agentsflower/tasks/.runtime/T-385.evidence/T-385.drive_failover.py)
that monkeypatches the chat subprocess to return canned output
and calls studio.execute_chat_query directly; case list is
fixed, one line each: each of the 8 failure-field shapes ->
502 envelope; ok:true; plain text; agy stream error line;
empty output; unparseable `{`-leading output; non-`{` output
for a non-agy tool. Assert the two defined error strings for
the last two middle cases.
## Acceptance criteria

- [ ] V-01: Each claimed failure-field shape at exit 0
  produces the 502 {ok:false,error:<detail>} envelope -
  independently reproduced.
- [ ] V-02: Success payloads (ok:true, is_error:false,
  stream-json success) and plain text reach the normal path
  unchanged.
- [ ] V-03: Empty output and unparseable `{`-leading output get
  their defined error strings.
- [ ] V-04: The new tests execute seven+ real exit-0 error cases
  plus a nonzero-exit case; test_studio.py green.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (137 run / 0 failed, OK in 72s)
- `git diff --check` -> pass
Criteria:
- V-01: pass - evidence: .agentsflower/tasks/.runtime/T-387.evidence/T-387.drive_chat_errors.out.txt - independent driver (T-387.drive_chat_errors.py, monkeypatched _chat_run plus the binary lookup, direct execute_chat_query calls against a temp target root) reproduced all 8 claimed failure-field shapes at exit 0, each returning 502 {ok:false,error:<detail>}: error string, type:"error", type:"result"+subtype:"error_*", ok:false, success:false, is_error:true, status:"error", status:"failed"
- V-02: pass - same evidence: ok:true result payload -> 200 reply="done" (agy), plain text -> 200 reply unchanged, agy stream-json with an error line -> 502 while healthy events parse normally, non-{ multi-line output for a non-agy tool (codex) -> 200 unchanged
- V-03: pass - same evidence: exact defined strings asserted and matched: empty output -> 502 "devin returned no output"; unparseable {-leading output -> 502 "devin returned malformed JSON output"
- V-04: pass - test_chat_exit0_json_error_payload_is_an_error in .agentsflower/tests/test_studio.py executes 7 real exit-0 error cases (whole-payload error field, is_error result, ok:false envelope, agy stream error event, explicit error event, empty output, truncated JSON) plus 1 nonzero-exit error case; test_studio.py green 137/137
New defects (outside the task):
- none
Cannot verify, needs:
- none
Proposed memory updates:
- none
