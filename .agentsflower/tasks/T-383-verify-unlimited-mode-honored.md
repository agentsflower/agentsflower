# T-T-383: Verify unlimited-mode honored (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-273 @ 29840b13ba567700b31c359aee6ecb81c937dc97
Independent check: none - independent verifier

## Goal

Independently verify T-273's artifact at the exact SHA
`29840b13ba567700b31c359aee6ecb81c937dc97` in a fresh detached
checkout and session. T-273 (F20a) found no code defect and
added two real-launch regression tests in test_run_task.py:
`test_unlimited_env_records_null_deadline_and_inherits_no_stale_bound`
(launches with AGENTFLOW_WORKER_TIMEOUT=0/TASK_TIMEOUT=0 and
with both unset record workerTimeout=None, deadline=None beside
a stale .env.json and a bounded sibling record) and
`test_positive_env_bounds_land_on_the_recorded_attempt`
(WORKER_TIMEOUT=2400 records 2400+deadline; TASK_TIMEOUT=7200
records the clamped remaining budget).

Procedure, fixed: (1) read the diff and Result - test-only;
(2) run both new tests and all of test_run_task.py;
(3) independently inspect a produced attempt record to confirm
workerTimeout/deadline are recorded as null under env=0;
(4) audit the claimed inertness: nothing reads T-NNN.env.json
leftovers and worker_bound resolves os.environ only;
(5) confirm the bounded-fallback disclosure for legacy
field-less records exists in code (startedAt + env-or-1200).
## Acceptance criteria

- [ ] V-01: Both new tests pass; they execute real fake-worker
  launches, not mocks of the bound computation.
- [ ] V-02: env=0/unset records workerTimeout=null deadline=null
  on the persisted attempt - independently inspected.
- [ ] V-03: Positive envs land bounded values (2400 and clamped
  7200 remainder) as claimed.
- [ ] V-04: Inertness claim verified: no .env.json reader;
  worker_bound reads os.environ only; legacy-record fallback is
  the documented T-227 semantic.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` -> pass (84 passed / 0 failed, 227s)
- `git diff --check` -> pass (empty output, exit 0)
Criteria:
- V-01: pass - both new tests pass individually ( and execute real launches, not mocks: RunTaskTests.launch subprocess-runs the real run_task.py (test_run_task.py:433-437) inside a disposable git repo (test_endcheck.py:95-112) with AGENTFLOW_DEVIN pointed at a real fake .cmd/.sh; attempt() reads the persisted attempt-record JSON under the runtime dir - evidence: .agentsflower/tasks/.runtime/T-383.evidence/T-383.v01-new-tests.txt
- V-02: pass - independently produced records via the real launcher: env=0 persists workerTimeout=null deadline=null (attempt n=2); both-unset persists the same nulls (attempt n=3), beside a stale T-001.env.json(2400/2400) and a field-less legacy record ( - evidence: .agentsflower/tasks/.runtime/T-383.evidence/T-383.v02-independent-launch.txt .agentsflower/tasks/.runtime/T-383.evidence/T-383.attempt-env0.json .agentsflower/tasks/.runtime/T-383.evidence/T-383.attempt-unset.json
- V-03: pass - independent launches: WORKER_TIMEOUT=2400 records workerTimeout=2400 and deadline-startedAt=2400.0s; TASK_TIMEOUT=7200 records the clamped remainder workerTimeout=7198.4 with deadline-firstStartedAt=7199.0<=7200; the test also proves a tighter per-attempt bound 45 wins over the loose task span ( - evidence: .agentsflower/tasks/.runtime/T-383.evidence/T-383.v03-positive-bounds.txt .agentsflower/tasks/.runtime/T-383.evidence/T-383.attempt-w2400.json .agentsflower/tasks/.runtime/T-383.evidence/T-383.attempt-task7200.json
- V-04: pass - no .env.json reader in .agentsflower/tools/ (grep of *.py: zero hits outside tests; conductor.ps1:222 only deletes a legacy conductor.env.json); worker_bound (run_task.py:1242-1265) resolves via env_seconds (196-202) = os.environ only, plus the TASK_TIMEOUT clamp against attempt-1 startedAt; the legacy field-less fallback lives in attempt_deadline (1280-1286): startedAt + env_seconds(AGENTFLOW_WORKER_TIMEOUT, WORKER_TIMEOUT=1200) - the T-227 semantic (commit 3fc9bba)
New defects (outside the task):
- none observed; note only: persisted records show managed devin workers launch with --permission-mode dangerous (pre-existing launcher behavior, outside T-273 scope)
Cannot verify, needs:
- nothing
Proposed memory updates:
- none
