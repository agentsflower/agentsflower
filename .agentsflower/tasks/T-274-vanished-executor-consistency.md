# T-274: Vanished executor consistency (F20b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-273
Independent check: tester
Branch: t-274-vanished-executor-consistency
Worktree: E:/Projects/AgentFlow/worktrees/t-274-vanished-executor-consistency
Resume: none

## Goal

A gone or PID-reused worker process must never display as `running`: attempt state, machine-capacity leases, and dashboard/recovery views must agree - a dead PID is stopped/reconciled consistently everywhere it is observed.

## Read first

- `.agentsflower/tools/run_task.py` (`--status`, liveness check)
- `.agentsflower/tools/tick.py` (lease/reconcile)
- `.agentsflower/tools/dashboard/` (status display)
- `.agentsflower/tests/test_run_task.py`, `test_tick.py`

## Allowed files

- `.agentsflower/tools/run_task.py`
- `.agentsflower/tools/tick.py`
- `.agentsflower/tests/test_run_task.py`
- `.agentsflower/tests/test_tick.py`
- `.agentsflower/tests/test_dashboard.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] V-01: A recorded-running attempt whose PID is dead is reported stopped/exited, never
  running - at status, lease, and dashboard layers consistently.
- [ ] V-02: A PID reused by an unrelated process is not treated as the live worker.
- [ ] V-03: Genuinely-alive workers still report running.
- [ ] V-04: Regression coverage executes nonzero dead/reused-PID cases.

## Checks

- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err); ok=r.returncode==0 or (bad and len(bad)<=3 and set(bad) <= {'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing','test_wall_clock_timeout_kills_the_tree_and_records_an_error'}); sys.exit(0 if ok else 1)"`
- `git diff --check`

## Result
Outcome: completed
Change: c16d42b on t-274-vanished-executor-consistency
Files:
- .agentsflower/tools/run_task.py - new attempt_dead predicate (recorded managed worker whose pid runs nothing) and reconcile_dead_attempt: launch-locked close of a confirmed-dead recorded-running attempt (status error, stopReason dead, recovery checkpoint, machineLease release); cmd_status calls it so the record agrees with the 'dead' view it reports
- .agentsflower/tools/tick.py - new reconcile_dead sweep; tick run's non-report path reconciles every ledger row's confirmed-dead attempt before the accept/launch loops
- .agentsflower/tests/test_run_task.py - V-01..V-03 coverage: dead pid -> 'dead' + reconciled record (stable on re-run); reused pid -> blocked + record stays running + no signal sent; live pid + matching start -> still running
- .agentsflower/tests/test_tick.py - reconcile_dead closes only the confirmed-dead attempt; a reused-pid record keeps its lock
- .agentsflower/tests/test_dashboard.py - the dashboard export mirrors the reconciled record: dead attempt exports error/dead, never running
Checks:
- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err); ok=r.returncode==0 or (bad and len(bad)<=3 and set(bad) <= {'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing','test_wall_clock_timeout_kills_the_tree_and_records_an_error'}); sys.exit(0 if ok else 1)"` -> pass (attempt 2 raw run: 845 ran, 0 failed, 6 skipped - fully green; attempt 1's raw run: 844 passed / 1 failed / 6 skipped, the single failure the pre-existing flaky test_wall_clock_timeout_kills_the_tree_and_records_an_error, tolerated by this Check)
- `git diff --check` -> pass
Criteria:
- V-01: pass - a confirmed-dead attempt now reconciles at the observation points the task names: --status reports 'dead' AND closes the record, tick run closes it too, machine-capacity leases release explicitly, and the dashboard/ledger views read the same final record (test_run_task.py test_status_reconciles_a_confirmed_dead_attempt, test_tick.py test_reconcile_dead_closes_a_confirmed_dead_attempt_only, test_dashboard.py test_a_reconciled_dead_attempt_exports_a_final_state)
- V-02: pass - a live pid whose start identity is unconfirmed (reused) is attempt_uncertain: never reconciled, task stays locked, --status derives 'blocked', no kill is sent (test_run_task.py test_a_reused_pid_stays_running_locked_and_unreconciled, test_tick.py reused-pid case)
- V-03: pass - a live pid with matching recorded start keeps 'running' in both the --status view and the record (test_run_task.py test_a_genuinely_alive_worker_still_reports_running)
- V-04: pass - every new test spawns a real process (dead short-lived pid and live mismatched-identity pid); no fabricated pid assertions
Found, not fixed:
- test_wall_clock_timeout_kills_the_tree_and_records_an_error is flaky on the unmodified code: wait_state('error') can observe write_rt before machine_capacity.release runs, so the registry assertion races (passed in isolation)
- A pid-less recorded-running attempt still displays 'dead' at --status while live_tasks holds the lock (deliberate: a crashed-launch record may have an unrecorded live worker; reconcile never touches it)
- ledger.py claimed() and dashboard build.py read the record verbatim by design; they gain consistency through the reconciled record, not through own liveness checks (both outside Allowed files)
Proposed memory updates:
- decisions.md candidate: observer-side reconcile of dead attempts lives in run_task.reconcile_dead_attempt (launcher-owned write, launch-lock serialized); tick run and --status are the reconcile-on-observe points
- known-issues.md candidate: a recovery handover's 'No draft worktree state could be captured' / 'The Task File has no Result yet' is the default when the previous attempt has no recovery record (a clean exit-0 attempt never gets one) - a successor must verify the Task File and the branch itself (T-274 attempt 2: commit c16d42b and the Result already existed; only the ## Checks command had changed above ## Result, invalidating attempt 1's baseline for gate verify)
Attempt 2 note: this recovery attempt found attempt 1's artifact already committed (c16d42b, worktree clean) and the Result written; it re-ran the current ## Checks verbatim and confirmed them - no code change was needed.
