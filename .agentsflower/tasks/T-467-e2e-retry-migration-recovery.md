# T-467: Operational-path evidence audit and gaps (F24a operations, decomposed from T-283)

Role: developer
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-476, T-266
Independent check: tester
Branch: t-467-e2e-retry-migration-recovery
Worktree: E:/Projects/AgentFlow/worktrees/t-467-e2e-retry-migration-recovery
Resume: none

## Goal

Close the operational end-to-end evidence gap without duplicating accepted coverage: inventory the existing retry, migration and recovery proofs, execute the relevant public-entry scenarios, and add only missing discriminating regression coverage in a new operations-focused test file. Defects found become precise seed proposals in the Result, not silent patches.

## Read first

- `.agentsflower/tests/test_scenarios.py` (quota recovery, interrupted merge, open-task migration, interrupted migration)
- `.agentsflower/tests/test_run_task.py`, `.agentsflower/tests/test_tick.py`, `.agentsflower/tests/test_worker_watchdog.py` (retry/dead-attempt/recovery coverage)
- `.agentsflower/tests/test_install.py` (migration fixture style)
- `.agentsflower/tools/run_task.py`, `.agentsflower/tools/tick.py`, `.agentsflower/tools/install.py` (public entries)
- `.agentsflower/docs/stage10-functional-repair-brief.md` (F24a)

## Allowed files

- `.agentsflower/tests/test_e2e_operations.py`

## Do not touch

- Product code, other test files, state files, ledger rows, remotes, pushes, deployment.
- `CHANGELOG.md`, `.agentsflower/VERSION`, `.agentsflower/state/decisions.md` - Stage-10 release bookkeeping is centralized in T-376.

## Port

PORT=8934

## Acceptance criteria

- [ ] O-01: The Result maps each required operational flow (retry, migration, recovery) to the exact pre-existing tests that already prove it through public entries, and names any remaining gap precisely.
- [ ] O-02: Retry evidence is executed or added for a controlled worker failure/stop followed by a normal retry path; attempt history and preserved artifacts are asserted.
- [ ] O-03: Migration evidence is executed or added for a disposable project with open tasks; ledger state, Task Files and project-owned memory survive as required.
- [ ] O-04: Recovery evidence is executed or added for dead/vanished/uncertain worker state; process state, lease visibility and ledger/need reporting stay consistent.
- [ ] O-05: `.agentsflower/tests/test_e2e_operations.py` contains only discriminating missing-link coverage (no copy-paste duplication of already accepted tests), executes nonzero cases, and every defect or unproven boundary is reported with a proposed seed.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_e2e_operations.py` - O-02, O-03, O-04, O-05
- `python -m unittest discover -s .agentsflower/tests` - O-01, O-05
- `git diff --check` - hygiene

## Result
Outcome: completed
Change: 58b008d447d6c0ba209050d14861556f9bf03d0c on t-467-e2e-retry-migration-recovery
Files:
- `.agentsflower/tests/test_e2e_operations.py` - added three operations-focused missing-link proofs: controlled-stop retry, public installer migration, and cross-observer dead/uncertain recovery.
Checks:
- `python -m unittest discover -s .agentsflower/tests -p test_e2e_operations.py` -> pass; final output:
  ```
  Ran 3 tests in 7.078s

  OK
  ```
- `python -m unittest discover -s .agentsflower/tests` -> pass; final output:
  ```
  Ran 968 tests in 727.852s

  OK (skipped=6)
  ```
- `git diff --check` -> pass (exit 0, no output)
Criteria:
- O-01: pass - the evidence map below names the exact pre-existing retry, migration and recovery proofs, distinguishes public-entry evidence from direct implementation-level evidence, and states the precise missing links that this task closed. evidence: `.agentsflower/tests/test_e2e_operations.py`
- O-02: pass - `ControlledStopRetryTest.test_controlled_stop_then_normal_retry_preserves_draft_and_attempt_history` drives a simulated worker that writes a draft, stops it through public `run_task.py T-001 --stop`, asserts `error/stopped`, the preserved draft, attempt recovery metadata and machine-lease release, then performs a normal `run_task.py T-001 devin` retry. The retry receives the `'stopped'`/`1 modified` handover, preserves and finishes the same draft, commits it, and leaves exactly attempts 1 and 2 as `error/stopped` then `exited/completed`. evidence: `.agentsflower/tests/test_e2e_operations.py`
- O-03: pass - `PublicMigrationOperationsTest.test_install_cli_update_preserves_open_tasks_memory_and_runtime_operability` seeds a disposable legacy `.agentflow` project with open `in progress` and `ready` ledger rows, two Task Files, project memory, a runtime record and a project-owned runbook, then invokes the real public installer command `python .agentsflower/tools/install.py <project> --update` as a subprocess. The migration reports `migrate:`, removes the legacy layout, preserves the open-task ledger, Task Files, project-owned memory and runtime record byte-for-byte, and the migrated public `ledger.py`, `gate.py task` and `run_task.py --status` entries still read the state. evidence: `.agentsflower/tests/test_e2e_operations.py`
- O-04: pass - `DeadAndUncertainRecoveryTest.test_dead_and_uncertain_states_are_consistent_across_public_observers` creates one confirmed-dead worker and one live process with mismatched start identity, each with a real machine-capacity lease, then executes public `tick.py run --json`. The dead attempt becomes `error/dead` with recovery metadata and releases its lease; the uncertain attempt remains `running`, keeps its lease, and is reported as an unconfirmed need. `tick.json` matches the public report, both ledger rows remain `in progress`, and public `run_task.py --status` subsequently reports the first task as `error`/`stop=dead` and the second as `blocked`. evidence: `.agentsflower/tests/test_e2e_operations.py`
- O-05: pass - the new file contains only the three missing-link joins listed below; it does not copy the accepted quota-retry, in-process migration, direct-tick or watchdog proofs. Nonzero operational cases execute: controlled-stop error and retry, dead reconciliation, and uncertain blocked recovery. No product defect was found. One scoped migration boundary remains unproven and has a proposed seed below. evidence: `.agentsflower/tests/test_e2e_operations.py`

Public evidence map:
- Retry, pre-existing public-entry proofs:
  - `.agentsflower/tests/test_scenarios.py::test_scenario_quota_limit_recovery_simulated` (lines 313-363): public `run_task.py` launch classifies a simulated provider limit, captures the draft, public `tick.py limit` records the hold, same-tool relaunch is refused while the hold stands, and a later successor continues the preserved draft through verify/accept.
  - `.agentsflower/tests/test_run_task.py::test_failed_attempt_captures_drafts_and_hands_over` (lines 1164-1205): public launches exercise implementation exit 2, same-candidate retry, cross-candidate retry, recovery capture and handover text.
  - `.agentsflower/tests/test_run_task.py::test_failed_handoff_keeps_a_recoverable_attempt` (lines 1118-1130): public launch failure leaves a recoverable error record, keeps the ledger open and releases the machine lease.
  - `.agentsflower/tests/test_run_task.py::test_resume_sha_keeps_drafts_bad_sha_refuses_and_start_fresh_resets` (line 1263): public launches exercise resume-SHA continuation, refusal of a bad SHA and start-fresh reset semantics.
  - `.agentsflower/tests/test_run_task.py::test_launch_status_and_stop_kills_the_tree` (line 719): public `--stop` terminates the controlled worker tree and records recovery, but that test ends at the stop and does not retry.
  - Remaining retry gap before this task: no proof joined a controlled `--stop` to the following normal retry while asserting the preserved artifact, both attempts, the handover and lease release together. The new controlled-stop retry test closes exactly that join.
- Migration, pre-existing evidence:
  - `.agentsflower/tests/test_scenarios.py::test_update_preserves_open_tasks_and_delivers_the_template` (lines 548-612): open ledger rows, Task Files and project memory survive byte-for-byte and post-migration `ledger.py`/`gate.py` subprocesses read them; however the migration itself is invoked in-process as `install.install(...)`, not through the public installer CLI.
  - `.agentsflower/tests/test_scenarios.py::test_legacy_update_moves_the_layout_and_a_second_update_is_a_no_op` (lines 637-660): runtime records move with the layout and a repeated update is a no-op; again the migration act is in-process.
  - `.agentsflower/tests/test_scenarios.py::test_an_interrupted_migration_recovers_without_data_loss` (lines 662-684): partial migration recovery preserves canonical content and leftovers without deletion; in-process.
  - `.agentsflower/tests/test_install.py` supplies the exact interruption/retry matrix in-process: `test_partial_migration_real_legacy_state_wins_over_stubs` (line 389), `test_partial_migration_keeps_richer_canonical_state` (line 413), `test_clean_migration_renames_wholesale` (line 438), `test_interrupted_rename_retry_converges` (line 451), `test_interrupted_merge_loop_retry_converges` (line 474), `test_interrupted_merge_loop_first_item_retry` (line 505), `test_interrupted_merge_swap_parked_loser_retry` (line 525), `test_interrupted_merge_swap_loser_return_retry` (line 558), `test_interrupted_leftover_rmdir_empty_dir_aborts_and_recovers` (line 590), `test_interrupted_leftover_rmdir_nonempty_keeps_leftover` (line 613), and `test_interrupted_leftover_rename_retry_converges` (line 637).
  - `.agentsflower/tests/test_install.py::WorkspaceInstallTests.test_install_and_update` (lines 922-940) covers ordinary workspace install/update behavior, but not a legacy migration carrying open tasks.
  - Remaining migration gap before this task: no test executed the real public `install.py <project> --update` command on a disposable legacy project with open tasks and then proved post-migration runtime operability through `run_task.py --status`. The new public migration test closes exactly that join.
- Recovery, pre-existing public-entry proofs:
  - `.agentsflower/tests/test_run_task.py::test_status_reconciles_a_confirmed_dead_attempt` (lines 829-853): public `--status` closes a confirmed-dead worker as `error/dead` and remains stable on a second read.
  - `.agentsflower/tests/test_run_task.py::test_a_reused_pid_stays_running_locked_and_unreconciled` (lines 855-877): public `--status` reports a reused/identity-mismatched pid as blocked, never dead, and does not reconcile it away.
  - `.agentsflower/tests/test_run_task.py::test_stop_with_unconfirmed_pid_identity_keeps_the_lock` (lines 787-825): public `--stop` refuses an identity-unconfirmed pid, keeps the lock, and closes the attempt only after the process is really gone.
  - `.agentsflower/tests/test_run_task.py::test_a_dead_workers_attempt_recovers_and_the_successor_is_told` (lines 1207-1231): a public relaunch closes a dead attempt, preserves its draft and hands the story to the successor.
  - `.agentsflower/tests/test_worker_watchdog.py::test_watchdog_never_kills_a_pid_whose_identity_is_unconfirmed` (lines 335-349) and `test_watchdog_gone_worker_is_closed_dead_once_cleanup_is_verified` (lines 351-364): public `--watchdog` keeps an uncertain identity locked but closes a verified-vanished worker as dead.
  - Supporting direct-level evidence, not counted as public-entry proof: `.agentsflower/tests/test_tick.py::test_an_unconfirmed_pid_is_a_need_and_keeps_the_lock` (lines 376-400) covers both missing and mismatched start identity through `tick.decide`; `test_reconcile_dead_closes_a_confirmed_dead_attempt_only` (lines 402-436) directly exercises `tick.reconcile_dead` for dead versus reused-pid records.
  - Remaining recovery gap before this task: the proofs were split among `--status`, relaunch, watchdog and direct tick functions; no public `tick.py run --json` scenario joined real machine-capacity lease visibility, tick's acted/need report, `tick.json`, ledger rows and subsequent `--status` for dead and uncertain workers in one fixture. The new cross-observer recovery test closes exactly that join.

Gaps closed by this task:
- Controlled stop -> preserved artifact -> normal retry -> attempt history/handover/lease release.
- Legacy open-task project -> real `install.py --update` subprocess -> byte-preserved memory/tasks/runtime -> migrated public ledger/gate/status operability.
- Confirmed-dead plus identity-uncertain workers -> real leases -> public tick report and `tick.json` -> ledger consistency -> public `--status` distinction.
Remaining boundaries and seeds:
- No product defect was found; no defect seed is needed.
- Unproven scoped boundary: legacy migration of a multi-repository `--workspace` installation carrying open tasks is still not exercised end to end. Proposed seed: add a future operations regression that seeds a workspace memory repository in legacy `.agentflow` layout with open ledger rows and Task Files plus separate product repositories, runs public `install.py <workspace> --update`, and asserts the workspace layout, `workspace.json`, open-task state and product-repository bytes remain correct.
- Live external provider behavior remains outside this task's controlled operational-machinery evidence. The existing explicit opt-in boundary is `.agentsflower/tests/test_scenarios.py::test_scenario_real_platform_launch_opt_in`; this task intentionally used simulated workers so provider availability did not confound retry/migration/recovery semantics.
Found, not fixed:
- none
Proposed memory updates:
- none
