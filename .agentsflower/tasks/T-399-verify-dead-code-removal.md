# T-T-399: Verify dead-code removal (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-280 @ 689600495e5ac4897cf5d894d028b0bd834a42fb
Independent check: none - independent verifier

## Goal

Independently verify T-280's artifact at the exact SHA
`689600495e5ac4897cf5d894d028b0bd834a42fb` in a fresh detached
checkout and session. T-280 removed proven-dead code:
`check_port` plus orphaned `import socket`/`import urllib.error`
and three unread `chat_path` fields in local_adapter.py,
`import limit_detection` in failover.py, `syncCriteriaFromDOM`
and `invalidateTreeCache` in studio.js; it also made `probe`
pass the already-probed model list to select_best_coding_model
instead of probing a second time, covered by a new regression
test asserting one probe call.

Procedure, fixed: (1) read the diff and Result - local_adapter.py,
failover.py, studio.js, test_local_adapter.py, test_failover.py
only; (2) run test_local_adapter.py and test_failover.py green;
(3) independently re-run the consumer searches: repo-wide grep
for each removed symbol must show zero live callers (definitions
and historical docs aside); (4) prove the live survivors stay
live: get_available_models, select_best_coding_model default
probe, transfer_session_context, chat_completion, FAILOVER_TIERS
each still have the callers the Result names - verify by
reading the call sites, not trusting the list; (5) drive the
`probe` command path and confirm one probe_all_runtimes call;
(6) confirm probe output and failover behavior unchanged.
## Acceptance criteria

- [ ] V-01: Independent grep proves zero live callers for
  every removed symbol (check_port, socket, urllib.error,
  chat_path x3, limit_detection, syncCriteriaFromDOM,
  invalidateTreeCache).
- [ ] V-02: Every claimed live survivor still has its named
  callers - call sites read directly.
- [ ] V-03: `probe` makes exactly one probe_all_runtimes call;
  output and best-model selection identical to before.
- [ ] V-04: test_local_adapter.py + test_failover.py green
  incl. the new once-only-probe regression.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_local_adapter.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_failover.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_local_adapter.py"` -> pass (24 passed / 0 failed) - evidence: .agentsflower/tasks/.runtime/T-399.evidence/T-399.check_test_local_adapter.txt
- `python -m unittest discover -s .agentsflower/tests -p "test_failover.py"` -> pass (14 passed / 0 failed) - evidence: .agentsflower/tasks/.runtime/T-399.evidence/T-399.check_failover_and_diffcheck.txt
- `git diff --check` -> pass (clean detached checkout of 6896004; extra `git diff --check HEAD~1 HEAD` on the commit diff also clean) - evidence: .agentsflower/tasks/.runtime/T-399.evidence/T-399.check_failover_and_diffcheck.txt
Criteria:
- V-01: pass - independent greps show zero live callers for every removed symbol: `check_port` appears only in 3 md docs (stage10 brief, coverage map, T-280 Task File); `socket` and `urllib.error` absent from local_adapter.py (only `urllib.request` remains, still used); `chat_path` has 0 py/js hits; `limit_detection` gone from failover.py with no `failover.limit_detection`/`from failover import` anywhere (remaining consumers import the module directly); `syncCriteriaFromDOM` and `invalidateTreeCache` have 0 repo-wide hits - evidence: .agentsflower/tasks/.runtime/T-399.evidence/T-399.v01_removed_symbol_greps.txt, .agentsflower/tasks/.runtime/T-399.evidence/T-399.v01_failover_reimport.txt
- V-02: pass - call sites read directly: `get_available_models` called at local_adapter.py:163 inside `select_best_coding_model` default; default-probe callers confirmed at local_adapter.py:282 (`chat` command), failover.py:199 (inside `resolve_failover_candidate`, def :155), studio.py:3869 (ollama path); `transfer_session_context` defined at failover.py:224, consumed by test_local_adapter.py:273; `chat_completion` called at local_adapter.py:287 and studio.py:3886, fake seam at test_studio.py:2289; `FAILOVER_TIERS` iterated at failover.py:125 in `get_failover_status`; also `_cloud_candidate_state` (:135), `probe_runtime` (:141 via probe_all_runtimes + tests :69,:93), `probe_all_runtimes` (failover.py:115, local_adapter.py:147,:252, tests) all still live - evidence: .agentsflower/tasks/.runtime/T-399.evidence/T-399.v02_callsites_1.txt, .agentsflower/tasks/.runtime/T-399.evidence/T-399.v02_callsites_2.txt
- V-03: pass - drove `main(["probe","--json"])`, `main(["probe"])` and an empty-runtimes probe with `probe_all_runtimes` mocked: exactly 1 call each, rc=0, best_model `deepseek-r1:8b` via ollama, None when empty; the inline flattening in `main()` is field-for-field identical to `get_available_models`, so output and best-model selection match the old two-probe path; failover.py change is only the unread `import limit_detection` line - evidence: .agentsflower/tasks/.runtime/T-399.evidence/T-399.v03_probe_drive.txt
- V-04: pass - test_local_adapter.py 24/24 and test_failover.py 14/14 green incl. new `test_probe_command_probes_runtimes_once` (verified standalone); whole suite as extra check: 833 passed / 0 failed / 6 skipped, matching the developer claim - evidence: .agentsflower/tasks/.runtime/T-399.evidence/T-399.v04_regression_test.txt, .agentsflower/tasks/.runtime/T-399.evidence/T-399.full_suite.txt, .agentsflower/tasks/.runtime/T-399.evidence/T-399.check_test_local_adapter.txt, .agentsflower/tasks/.runtime/T-399.evidence/T-399.check_failover_and_diffcheck.txt
New defects (outside the task):
- none found; T-280's own noted stale `state.treeCache` caveat stands as already reported there
Cannot verify, needs:
- nothing
Proposed memory updates:
- none
