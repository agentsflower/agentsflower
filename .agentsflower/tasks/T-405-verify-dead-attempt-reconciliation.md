# T-T-405: Verify dead-attempt reconciliation (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-274 @ c16d42b15de0bcff079b929189b67d2045945206
Independent check: none - independent verifier

## Goal

Independently verify T-274's artifact at the exact SHA
`c16d42b15de0bcff079b929189b67d2045945206` in a fresh
detached checkout and session. T-274 added run_task.py
`attempt_dead` (recorded managed worker whose pid runs
nothing) + `reconcile_dead_attempt` (launch-locked close of
a confirmed-dead recorded-running attempt: status error,
stopReason dead, recovery checkpoint, machineLease
release), wired cmd_status to reconcile what it reports,
and added tick.py `reconcile_dead` sweeping ledger rows
before the accept/launch loops.

Procedure, fixed: (1) read the diff and Result -
run_task.py, tick.py, test_run_task.py, test_tick.py,
test_dashboard.py only; (2) run those three test files
green; (3) independently produce a dead recorded-running
attempt (real short-lived process whose pid exits) and
confirm `--status` reports dead AND closes the record with
the claimed fields, idempotent on re-run; (4) produce a
live reused-pid case (recorded start mismatched) and
confirm it stays running+locked, never reconciled, no
signal sent; (5) produce a live matching-start case and
confirm running in both view and record; (6) confirm tick
run's reconcile_dead closes only confirmed-dead attempts
and the dashboard export mirrors the reconciled state.
## Acceptance criteria

- [ ] V-01: Dead recorded-running attempt reconciles at
  --status and tick with the claimed record fields and
  lease release; idempotent.
- [ ] V-02: Reused-pid attempt stays running+locked,
  unreconciled, unsignalled - independently reproduced.
- [ ] V-03: Live matching attempt reports running in view
  and record.
- [ ] V-04: Dashboard export mirrors the reconciled record;
  all new tests use real processes.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_tick.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` -> pass (87 passed / 0 failed, fully green)
- `python -m unittest discover -s .agentsflower/tests -p "test_tick.py"` -> pass (62 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"` -> pass (57 passed / 0 failed)
- `git diff --check` -> pass (no output)
Criteria:
- V-01: pass - V-01: pass - ; independent fixture (verified SHA's tools in a disposable repo, real `python -c "pass"` dead pid): `--status` reported `dead` AND closed the record (status=error, stopReason=dead, finishedAt, recovery checkpoint, note "dead: process gone without a final state") and released a real machine_capacity lease token; re-run printed `error`/stop=dead with the record byte-identical - idempotent, never "running"; `tick.py run --json` reconciled exactly the dead record (acted: T-903 reconcile) with the same fields and lease release evidence: .agentsflower/tasks/.runtime/T-405.evidence/T-405.repro_dead_reconcile.log
- V-02: pass - V-02: pass - same log; a live sleeper on the recorded pid with a mismatched recorded start reported `blocked`, the record stayed `running` with no stopReason/finishedAt/recovery, and the foreign process stayed alive through `--status` AND `tick.py run` (reused-pid record never reconciled, no signal sent) evidence: 
- V-03: pass - V-03: pass - same log; a live sleeper with matching recorded start reported `running` at --status and the record kept `running` evidence: 
- V-04: pass - V-04: pass - same log (dashboard attach_runtime exported the reconciled T-903 as status=error/stopReason=dead, never running, and T-904 verbatim as running); the new tests in the diff spawn real subprocesses (dead `python -c "pass"` and live `time.sleep` pids), no fabricated pids evidence: 
New defects (outside the task):
- none observed; the known-issues flake test_wall_clock_timeout_kills_the_tree_and_records_an_error did not fire in this run (test_run_task.py fully green)
Cannot verify, needs:
- nothing
Proposed memory updates:
- none beyond the developer's own proposals on T-274, which this run corroborates (observer-side reconcile in run_task.reconcile_dead_attempt; --status and tick run are the reconcile-on-observe points; a second --status prints the closed record as `error` with `stop=dead`, not the word `dead` alone)
Session notes:
- review isolation held: the tester checkout stayed detached at c16d42b15de0bcff079b929189b67d2045945206 and clean; all fixture state lived in TEMP; the T-274 Task File was not touched by this session (its pre-launch modification predates this attempt)
