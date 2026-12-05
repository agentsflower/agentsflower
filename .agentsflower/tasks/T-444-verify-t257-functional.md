# T-444: Verify real context handover (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-257
Independent check: none
Branch: t-444-verify-t257-functional
Worktree: E:/Projects/AgentFlow/worktrees/t-444-verify-t257-functional
Resume: none
Verifies: T-257 @ 1cfed77097684ec44a3bf6fa31a7ffa185a26ff6

## Goal

Independently verify T-257 artifact 1cfed77097684ec44a3bf6fa31a7ffa185a26ff6 in a detached checkout by checklist:
(1) read failover.py is_candidate_switch/failover_notice/transfer_session_context
and run_task.py handover_note; (2) drive the real run_task launch path with the
existing fake-CLI fixtures - a first launch (no switch claim), a same-candidate
retry (recovery context, no switch claim) and a different-candidate relaunch
(switch claim naming from->to, carrying saved context); (3) call
transfer_session_context directly on a no-switch input and confirm the history
is unchanged; (4) grep produced messages for the removed canned migration
wording; (5) run the task's Checks and record results.

## Read first

- `.agentsflower/tasks/T-257-real-context-handover.md` (contract under test, Result at 1cfed77097684ec44a3bf6fa31a7ffa185a26ff6)
- `.agentsflower/tools/failover.py` (is_candidate_switch, failover_notice, transfer_session_context)
- `.agentsflower/tools/run_task.py` (handover_note, launch handover assembly)

## Allowed files

- `.agentsflower/tasks/.runtime/T-444.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_failover.py"` (in a checkout of 1cfed77097684ec44a3bf6fa31a7ffa185a26ff6)
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` (in a checkout of 1cfed77097684ec44a3bf6fa31a7ffa185a26ff6)

## Acceptance criteria

- V-01: [functional] a real transition to a different candidate (e.g. devin->other tool) produces a handover naming the from->to switch and carrying the previous attempt saved context
- V-02: [functional] same-candidate retry carries the recovery context but makes no switch claim; first launch and no-switch paths produce no switch notice; transfer_session_context leaves history unchanged without a real switch
- V-03: [functional] the canned "seamless migration" wording is gone from produced messages
- V-04: [functional] both focused suites pass at 1cfed77097684ec44a3bf6fa31a7ffa185a26ff6; record pass/fail counts

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_failover.py"` -> pass (18 ran / 0 failed) at 1cfed77097684ec44a3bf6fa31a7ffa185a26ff6 - evidence: .agentsflower/tasks/.runtime/T-444.evidence/T-444.check1-test_failover.txt
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` -> pass (90 ran / 0 failed) at 1cfed77097684ec44a3bf6fa31a7ffa185a26ff6 - evidence: .agentsflower/tasks/.runtime/T-444.evidence/T-444.check2-test_run_task.txt; the first run recorded 89 passed / 1 environmental error (PermissionError reading the disposable fixture's T-001.json in test_attempt_records_launch_identity; passes in isolation and on the full-suite re-run - T-444.evidence/T-444.flake-note.txt)
Criteria:
- V-01: pass - a real devin->codex relaunch through the actual run_task.py launch path (existing fake-CLI fixtures, disposable project) produced handover "The task was switched to a different candidate: devin -> codex" carrying the previous attempt's saved context verbatim ('implementation' end reason, preserved draft "1 modified + 1 untracked", repo path/branch/HEAD); the handover reached the new worker's prompt - evidence: .agentsflower/tasks/.runtime/T-444.evidence/T-444.handover-scenarios.json (scenario3_different_candidate) and .agentsflower/tasks/.runtime/T-444.evidence/T-444.scenario3-worker-log.txt (handover_in_worker_log=true)
- V-02: pass - same-candidate devin retry carried the recovery context ('implementation', draft counts, preserved paths) with no "different candidate" claim; the first launch's attempt record has no handover key at all; failover.transfer_session_context returned the history unchanged on all four no-switch inputs (same tool, missing to-candidate, missing from-tool, empty to-candidate) and appended a notice only for a provable devin->codex switch - evidence: .agentsflower/tasks/.runtime/T-444.evidence/T-444.handover-scenarios.json (scenario1_first_launch, scenario2_same_candidate_retry, transfer_session_context)
- V-03: pass - the canned "seamlessly migrated / Full conversation and task contract preserved" wording is gone from every produced message: scan of all emitted notices/handovers for seamlessly/migrated/Full conversation/task contract preserved/reached quota or limit -> zero hits (.agentsflower/tasks/.runtime/T-444.evidence/T-444.handover-scenarios.json canned_scan_all_messages=[]); source grep finds the phrases only in the test asserting their absence and a docstring stating they are never claimed - evidence: .agentsflower/tasks/.runtime/T-444.evidence/T-444.handover-scenarios.json produced_messages
- V-04: pass - focused suites at the verified SHA: test_failover.py 18/18 OK, test_run_task.py 90/90 OK (first run 89/1 environmental, cleared on re-run); review isolation held - detached checkout stayed clean at 1cfed77, developer worktree and branch t-257-real-context-handover unchanged at 1cfed77
New defects (outside the task):
- test_attempt_records_launch_identity can flake on Windows under the full suite (PermissionError reading the temp tasks/.runtime/T-001.json while a just-spawned worker still holds the file); passes in isolation and on re-run; same category as the already-recorded test_register_pool_serializes_concurrent_mint flake - pre-existing fixture/OS race, path untouched by the artifact
Cannot verify, needs:
- none
Proposed memory updates:
- none
