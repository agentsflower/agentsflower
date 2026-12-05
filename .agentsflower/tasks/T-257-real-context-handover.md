# T-257: Real context handover (F11c)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-355
Independent check: tester
Branch: t-257-real-context-handover
Worktree: E:/Projects/AgentFlow/worktrees/t-257-real-context-handover
Resume: 1cfed77097684ec44a3bf6fa31a7ffa185a26ff6

## Goal

The failover/switch handover message must follow a real supported transition: it is only produced when an actual candidate switch occurred, and carries saved context from the previous attempt - not a canned message on an unperformed switch.

## Read first

- `.agentsflower/tools/failover.py` (switch message site)
- `.agentsflower/tools/run_task.py` (attempt/launch context)
- `.agentsflower/tests/test_failover.py`

## Allowed files

- `.agentsflower/tools/failover.py`
- `.agentsflower/tools/run_task.py`
- `.agentsflower/tests/test_failover.py`
- `.agentsflower/tests/test_run_task.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] H-01: Handover message is produced only after a real supported transition to a
  different candidate.
- [ ] H-02: The message carries actual saved context (prior attempt state), verifiable in content.
- [ ] H-03: No-switch paths produce no handover message.
- [ ] H-04: Regression coverage executes nonzero switch/no-switch cases.

## Checks

- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err); ok=r.returncode==0 or (bad and len(bad)<=3 and set(bad) <= {'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing','test_wall_clock_timeout_kills_the_tree_and_records_an_error','test_register_pool_serializes_concurrent_mint'}); sys.exit(0 if ok else 1)"`
- `git diff --check`

## Result
Outcome: completed
Change: 1cfed77097684ec44a3bf6fa31a7ffa185a26ff6 on t-257-real-context-handover
Files:
- .agentsflower/tools/failover.py - added `is_candidate_switch` (recorded executor tool differs = real supported transition; same tool / missing either side = no switch) and `failover_notice` (empty without a real transition; otherwise names `from -> to` and carries `saved` verbatim); `transfer_session_context` now returns the history unchanged on a no-switch call and appends the notice only for a provable switch, dropping the canned "seamlessly migrated / Full conversation and task contract preserved" claim
- .agentsflower/tools/run_task.py - `handover_note(prev, fresh, to)` appends "The task was switched to a different candidate: `from -> to`" only when `failover.is_candidate_switch(prev, to)`; the launch passes the new attempt as `to`; the recovery handover itself is unchanged (produced only behind `prev` + `recovery`/`stopReason`, still carrying paths/counts)
- .agentsflower/tests/test_failover.py - `TestSwitchHandoverMessage`: switch predicate truth table, unchanged history on no-switch, notice carrying saved context on a real switch, absence of the canned wording
- .agentsflower/tests/test_run_task.py - `fake_codex` fixture; draft-capture test now covers same-candidate retry (handover carries context, no switch claim) and a real devin->codex transition (names the switch, same saved context, propagates into the prompt log); dead-worker/resume tests unchanged in intent
Checks:
- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err); ok=r.returncode==0 or (bad and len(bad)<=3 and set(bad) <= {'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing','test_wall_clock_timeout_kills_the_tree_and_records_an_error','test_register_pool_serializes_concurrent_mint'}); sys.exit(0 if ok else 1)"` -> pass (full suite green this run, no whitelist needed); focused re-runs: test_failover.py 18/18 ok, test_run_task.py 90/90 ok
- `git diff --check` -> pass
Criteria:
- H-01: pass - `failover_notice`/`transfer_session_context` emit a notice only when `is_candidate_switch` proves the recorded executor changed (devin->codex, devin->manual, manual->devin); `handover_note` names the transition only under the same predicate. Reading note: the recovery handover line itself (the `handover` field on the successor) is intentionally still produced on same-candidate retries - `test_scenarios.py::test_scenario_quota_limit_recovery_simulated` requires it (same-tool relaunch after a limit hold must carry `'limit'` + `"1 modified"`) and that file is outside Allowed files, so "handover message" here means the switch-claiming element of the message
- H-02: pass - the notice carries `saved` verbatim; the launch-path handover keeps the real captured recovery (stop reason + `N modified + M untracked` path counts) and the tests assert it in message content
- H-03: pass - no-switch paths produce no switch message: `failover_notice` returns "", `transfer_session_context` returns the history unchanged, and the attempt handover contains no switch claim when `is_candidate_switch` is false (same tool, or either side missing a recorded executor)
- H-04: pass - `test_failover.py` (18 tests) exercises real-switch and no-switch cases; `test_run_task.py` exercises a same-candidate retry (no switch claim) and a nonzero devin->codex switch end-to-end
Question or reason:
Found, not fixed:
- (attempt-1 note, verified plausible but not reproduced this run) `test_studio.py::test_register_pool_serializes_concurrent_mint` can flake on Windows under the full suite (`FileNotFoundError` on a temp project's `tasks.md`); passes in isolation; file outside Allowed files - pre-existing concurrency/fixture race, left for a Studio-scoped task
Proposed memory updates:
- none
