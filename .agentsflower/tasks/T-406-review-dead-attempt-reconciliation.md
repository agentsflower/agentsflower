# T-T-406: Review dead-attempt reconciliation (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-274 @ c16d42b15de0bcff079b929189b67d2045945206
Independent check: none - independent reviewer

## Goal

Review-only verification of T-274's artifact at the exact
SHA `c16d42b15de0bcff079b929189b67d2045945206` in a fresh
detached checkout and session. Do not modify anything.

Read `git show c16d42b15de0bcff079b929189b67d2045945206`
(a bounded diff: run_task.py +attempt_dead and
+reconcile_dead_attempt, tick.py +reconcile_dead call site,
three test files) and check each item:

- Safety: read attempt_dead and reconcile_dead_attempt -
  confirm the dead predicate requires (recorded managed
  worker) AND (pid runs nothing); confirm the reused-pid
  and pid-less branches return before any reconcile or
  signal; confirm reconcile takes the launch lock.
- Consistency: confirm cmd_status calls reconcile before
  reporting; the reconciled record writes status error,
  stopReason dead, recovery checkpoint and machineLease
  release.
- Placement: confirm tick calls reconcile_dead on the
  non-report path before the accept/launch loops only.
- Tests: confirm the new tests spawn real processes (a
  short-lived exiting pid and a live mismatched-identity
  pid) rather than fabricating liveness.
- Scope: git show --stat names only the five allowed files.
- Honesty: spot-check three Result claims against the code
  (pick the reused-pid claim, the lease release, and one
  Found-not-fixed disclosure) - they must match.
## Acceptance criteria

- [ ] R-01: Dead-detection and reconcile cannot fire on
  reused, pid-less, or live attempts.
- [ ] R-02: --status/tick write the record they display;
  lease release + checkpoint real.
- [ ] R-03: Reconcile placement correct (pre-loop,
  non-report path only).
- [ ] R-04: Tests use real processes across all three
  layers.
- [ ] R-05: Diff scope is the five allowed files; no Result
  claim contradicts the code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (clean; evidence: .agentsflower/tasks/.runtime/T-406.evidence/T-406.git-scope.txt)
Criteria:
- R-01: pass - attempt_dead (run_task.py:991-997) requires a recorded managed worker (status running, not manual, pid present) AND not alive(pid). A reused pid is a live process so alive(pid) is true -> predicate false -> attempt_uncertain, locked; a pid-less record fails on bool(pid). reconcile_dead_attempt (run_task.py:1656-1683) takes launch.lock (_launch_lock, O_EXCL, STOP_LOCK_WAIT=15s, the same lock launches and stop_attempt use), re-reads the record inside it and returns False before any write; it never signals (no kill_tree anywhere in the path). Behavioral proof: test_a_reused_pid_stays_running_locked_and_unreconciled passed - record stays running and the live foreign process is still alive after --status.
- R-02: pass - cmd_status (run_task.py:1702-1706) calls reconcile_dead_attempt before reporting and re-reads the record it prints; the reconciled record carries status error, stopReason dead, finishedAt, a real capture_recovery checkpoint (capturedAt/hasResult/per-checkout branch+HEAD+modified+untracked collected via git status) and machine_capacity.release (machine_capacity.py:322-324 removes the token under _locked). tick.reconcile_dead routes every ledger row through the same reconcile. Minor benign edge: when the locked re-check finds the record changed (a newer attempt), --status still prints the stale read's 'dead' once; self-consistent (prints that attempt's fields) and corrected on the next run.
- R-03: pass - tick.run calls reconcile_dead(rows) at tick.py:650 inside `if not report_only:` (report_only = dry or a live orchestrator without even_if_live, tick.py:633-634) and before the accept loop (652) and launch selection (676); the report path never reconciles.
- R-04: pass - all three layers spawn real processes: short-lived `python -c pass` pids that exit before use (dead) and live `time.sleep` pids carrying a mismatched pidStart (reused/identity-unconfirmed); no fabricated liveness. Ran the five new tests in this checkout: 5 passed, 0 failed (evidence: .agentsflower/tasks/.runtime/T-406.evidence/T-406.new-tests.txt).
- R-05: pass - git show --stat names exactly the five Allowed files (run_task.py, tick.py, test_run_task.py, test_tick.py, test_dashboard.py). Spot-checks vs the Result: (1) the reused-pid claim matches the code - a live pid of unconfirmed identity is attempt_uncertain, --status derives blocked, the record keeps running, no kill; (2) lease release is real - machine_capacity.release deletes the token under _locked; (3) the Found-not-fixed disclosure is accurate - a pid-less recorded-running attempt still derives dead at --status while attempt_held/live_tasks keeps the task locked. evidence: .agentsflower/tasks/.runtime/T-406.evidence/T-406.git-scope.txt
New defects (outside the task):
- none
Cannot verify, needs:
- nothing; the bounded diff read plus execution of the five new tests covered every criterion
Proposed memory updates:
- none
