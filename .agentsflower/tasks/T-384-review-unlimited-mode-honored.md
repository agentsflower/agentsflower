# T-T-384: Review unlimited-mode honored (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-273 @ 29840b13ba567700b31c359aee6ecb81c937dc97
Independent check: none - independent reviewer

## Goal

Review-only verification of T-273's artifact at the exact SHA
`29840b13ba567700b31c359aee6ecb81c937dc97` in a fresh detached
checkout and session. Do not modify anything.

Read `git show 29840b13ba567700b31c359aee6ecb81c937dc97` and
judge:

- Test reality: the two tests perform real fake-worker launches
  and read the persisted attempt records - not mocked-boundary
  stand-ins; the assertions are nonzero and specific.
- Coverage shape: env=0, env-unset, env=2400, env=7200 and the
  stale-record/stale-.env.json/bounded-sibling cases are all
  exercised.
- Correctness of claims: worker_bound's env-only resolution
  and the legacy-record bounded fallback are as the Result
  describes (verify in run_task.py).
- Scope: test_run_task.py only.
- Honesty: every Result claim matches the code; the
  "positive env bounds by design" disclosure is accurate.
## Acceptance criteria

- [ ] R-01: Tests execute real launches with nonzero record
  assertions.
- [ ] R-02: All env/boundary cases claimed are actually
  covered.
- [ ] R-03: env-only bound resolution and legacy fallback
  verified in code.
- [ ] R-04: Diff scope is test_run_task.py only.
- [ ] R-05: No Result claim contradicts the code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (rc=0 on the clean detached worktree and on fb63b6b..29840b1; evidence: .agentsflower/tasks/.runtime/T-384.evidence/T-384.diffcheck.txt)
Criteria:
- R-01: pass - real launches, nonzero assertions: launch() spawns `python run_task.py` in a disposable repo (test_run_task.py:433-437), fake_devin is a real .cmd executable registered via AGENTFLOW_DEVIN (fake_tool, test_run_task.py:22-31), attempt() reads the persisted .runtime/T-001.json; assertions pin returncode, attempt n, exact workerTimeout (2400/45/None) and deadline deltas; I ran both new tests at the Verifies SHA: OK (evidence: .agentsflower/tasks/.runtime/T-384.evidence/T-384.newtests.txt)
- R-02: pass - every claimed case is exercised: env=0 (launch 1 of the unlimited test), env-unset (launch 2; setUp strips all AGENTFLOW_* from os.environ at test_run_task.py:408, so the vars are genuinely absent), WORKER_TIMEOUT=2400 and TASK_TIMEOUT=7200 plus a 45+7200 combination (positive test), legacy pre-fields record (attempt n=1, asserted untouched), stale T-001.env.json carrying 2400s (inert: a read would have refused the launch via the task-duration budget since the legacy attempt started 2026-11-01; file asserted still present), bounded sibling (the legacy record is read as bounded by the watchdog fallback, and in the positive test the workerTimeout=2400 record does not clamp later attempts: n=2 records ~7199, n=3 records 45)
- R-03: pass - env-only resolution verified in run_task.py: worker_bound (1242-1265) consults only env_seconds(AGENTFLOW_WORKER_TIMEOUT/AGENTFLOW_TASK_TIMEOUT) plus attempts[0].startedAt for the remaining-budget clamp; env_seconds (196-201) maps missing/invalid/0 to the default; the legacy fallback in attempt_deadline (1280-1286) is exactly startedAt + env-or-WORKER_TIMEOUT(=1200), and attempt_unbounded (1289-1292) matches the Result description (evidence: .agentsflower/tasks/.runtime/T-384.evidence/T-384.codeevidence.txt)
- R-04: pass - `git show --stat 29840b1`: 1 file changed, +77, .agentsflower/tests/test_run_task.py only (evidence: .agentsflower/tasks/.runtime/T-384.evidence/T-384.diffcheck.txt)
- R-05: pass - every Result claim matches the code: deadline = startedAt + workerTimeout at record write (run_task.py:2037-2041); TASK_TIMEOUT clamps to the remaining span and the tighter per-attempt bound wins (1259-1264); no Python tool reads T-NNN.env.json (only conductor.ps1's own conductor.env.json, a different file); watchdog-side coverage exists in test_worker_watchdog.py (W-01 tests); the "positive env bounds by design" disclosure is accurate (worker_bound reads the launcher process env; project-rules.md prescribes =0). The developer's "805 passed / 0 failed, 6 skipped" reproduces exactly at this SHA: my independent run at 29840b1 ran 805 tests, OK, skipped=6, exit 0 (evidence: .agentsflower/tasks/.runtime/T-384.evidence/T-384.fullsuite.txt)
New defects (outside the task):
- none; wording note only - L-02's "bounded sibling record" is literally the watchdog-interpreted legacy record inside the unlimited test, while a positive-workerTimeout sibling is proven inert in the positive test; the substance is fully covered either way
Cannot verify, needs:
- nothing; the historical F20a User-level env-var detail is context, not a code claim
Proposed memory updates:
- stage10-coverage-map: T-273 artifact 29840b1 independently reviewed at exact SHA by T-384 - pass; the named known-bad test_git_init_dry_run_creates_nothing now passes at this base (repair landed upstream of fb63b6b)
