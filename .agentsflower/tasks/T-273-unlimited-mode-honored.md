# T-273: Real unlimited mode honored (F20a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-273-unlimited-mode-honored
Worktree: E:/Projects/AgentFlow/worktrees/t-273-unlimited-mode-honored
Resume: none

## Goal

`WORKER_TIMEOUT=0`/`TASK_TIMEOUT=0` must produce deadline=null end-to-end for new launches: no stale 2400s default may be silently inherited via attempt records, launch config files, or cached state. Verify the recorded `workerTimeout`/`deadline` on a real launch path and prove positive explicit values still impose bounds.

## Read first

- `.agentsflower/tools/run_task.py` (`worker_bound`, `attempt_deadline`, record write)
- `.agentsflower/tests/test_run_task.py` (timeout tests)
- Launch configuration files read by run_task.py

## Allowed files

- `.agentsflower/tools/run_task.py`
- `.agentsflower/tests/test_run_task.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] L-01: With both env values 0/unset, a new attempt records deadline=null and
  workerTimeout=None - proven on the recorded attempt, not the code path alone.
- [ ] L-02: No launch path inherits a stale 2400/default where the operator set unlimited.
- [ ] L-03: Explicit positive AGENTFLOW_WORKER_TIMEOUT/AGENTFLOW_TASK_TIMEOUT still impose bounds.
- [ ] L-04: Regression coverage executes nonzero bounded/unbounded cases.

## Checks

- `python -c "import re,subprocess,sys;r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True);err=r.stderr or '';bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err);ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad)<={'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing'});sys.exit(0 if ok else 1)"` (tolerates ONLY the two named known-bad tests: the residual watchdog escape and the dry-run fixture isolation defect tracked as T-369; any other failure or >2 fails the check)
- `git diff --check`

## Result
Outcome: completed
Change: 29840b1 on t-273-unlimited-mode-honored
Files:
- .agentsflower/tests/test_run_task.py - two real-launch regression tests proving recorded workerTimeout/deadline for 0/unset/positive timeout envs beside stale attempt records and a stale T-001.env.json launch config
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (805 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- L-01: pass - test_unlimited_env_records_null_deadline_and_inherits_no_stale_bound (.agentsflower/tests/test_run_task.py): real launches with AGENTFLOW_WORKER_TIMEOUT=0/AGENTFLOW_TASK_TIMEOUT=0 and with both unset record workerTimeout=None, deadline=None on the persisted attempt (fields present, attempt_unbounded true)
- L-02: pass - same test: a pre-fields legacy record, a stale T-001.env.json carrying 2400s and a bounded sibling record all stay inert; audit found no reader of .env.json leftovers and worker_bound resolves only os.environ - nothing to fix
- L-03: pass - test_positive_env_bounds_land_on_the_recorded_attempt (.agentsflower/tests/test_run_task.py): WORKER_TIMEOUT=2400 records workerTimeout=2400 and deadline=startedAt+2400; TASK_TIMEOUT=7200 records the clamped remaining budget; the tighter per-attempt bound wins
- L-04: pass - the two new tests run five real fake-worker launches covering nonzero bounded and unbounded cases; watchdog-side coverage lives in .agentsflower/tests/test_worker_watchdog.py
Found, not fixed:
- A positive AGENTFLOW_WORKER_TIMEOUT inherited in the launching process's own env still bounds attempts by design (the F20a host case was such a User-level var): the bound source is the launcher env, operators pass =0 per project-rules.md - contract, not a defect.
- Legacy records without workerTimeout/deadline fields keep the intentional bounded fallback (startedAt + env-or-1200) for watchdog enforcement even under env=0 - deliberate T-227 semantics ('an old record is never silently unbounded'), outside this task's new-launch scope.
Proposed memory updates:
- stage10-coverage-map T-273 row: F20a verified - no code defect; recorded-attempt regression tests added at 29840b1.
