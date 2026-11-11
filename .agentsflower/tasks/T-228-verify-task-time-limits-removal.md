# T-228: Independently verify removal of mandatory task time limits

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 9
Depends on: none
Verifies: T-227 @ 3fc9bba934996538a81377a08e923e0a87ac8b40
Independent check: none - independent reviewer

## Goal

Independently review this exact artifact in a fresh detached checkout and
session. T-227 removed the mandatory/default task wall clock
(`AGENTFLOW_WORKER_TIMEOUT`) and cumulative duration cap
(`AGENTFLOW_TASK_TIMEOUT`): unlimited is the default, a user-selected positive
bound is a documented opt-in. Prove the behavior by reproducing it - do not
trust the tests alone. Do not change code, the Developer worktree, or any
record outside your granted evidence folder. Report the worst criterion as the
verdict.

## Read first

- `E:/Projects/AgentFlow/code/.agentsflower/tasks/T-227-remove-task-time-limits.md`
- `.agentsflower/tools/run_task.py`
- `.agentsflower/tools/ledger.py`
- `.agentsflower/tests/test_worker_watchdog.py`
- `.agentsflower/tests/test_run_task.py`

## Allowed files

- `.agentsflower/tools/run_task.py`
- `.agentsflower/tools/conductor.ps1`
- `.agentsflower/tests/`
- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/state/decisions.md`
- `.agentsflower/VERSION`
- `AGENTS.md`
- `CHANGELOG.md`
- `GUIDE.md`
- `GUIDE.ru.md`

## Do not touch

- All source, tests, settings, branches, the Developer worktree and existing
  installations.
- Do not commit. Only write the Result in this task and review evidence in the
  granted folder.

## Acceptance criteria

- [ ] V-01: Unlimited default verified by reproduction: with no bound env a
  managed non-manual launch persists no enforced bound (the documented null
  encoding), the worker spawns the tool unbounded, and `--watchdog` reports
  and skips a deadline-less attempt while still stopping an attempt past a
  recorded deadline.
- [ ] V-02: User-selected bound verified: a positive `AGENTFLOW_WORKER_TIMEOUT`
  bounds an attempt end to end; a positive `AGENTFLOW_TASK_TIMEOUT` caps
  cumulative duration from attempt 1 with a `budget_stop` refusal once
  exhausted; `0` (the documented spelling) disables each consistently.
- [ ] V-03: Legacy fallback verified: a record without persisted
  `workerTimeout`/`deadline` still resolves the bounded `startedAt + bound`
  fallback; only this-version null records are skipped by the watchdog.
- [ ] V-04: Non-time controls unchanged: attempt/identical-failure/tool-switch
  budgets, capacity claim, power guard, leftover and start-identity guards,
  nested-launch refusal, `--stop`, `--manual`, recovery capture, limit
  detection and all probe/network/version timeouts behave as before.
- [ ] V-05: Documentation consistent: `run_task.py` header, protocol Runtime
  state and Launching workers sections, `GUIDE.md` and `GUIDE.ru.md` describe
  the unlimited default and bounded opt-in with no stale "never unbounded" or
  fixed-default claims; `CHANGELOG.md` (2.18.2), `.agentsflower/VERSION`,
  `AGENTS.md` version line and dated `decisions.md` entry are present and in
  step.
- [ ] V-06: Evidence quality: the full `python -m unittest discover -s
  .agentsflower/tests` suite and `git diff --check` pass on this exact SHA;
  the diff stays inside the Allowed files and touches only time-limit
  machinery and its docs/tests.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `python -m unittest discover -s .agentsflower/tests -p "test_worker_watchdog.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (655 passed / 0 failed, 4 skipped; evidence: E:/Projects/AgentFlow/code/.agentsflower/tasks/.runtime/T-228.evidence/check-full-suite.log)
- `python -m unittest discover -s .agentsflower/tests -p "test_worker_watchdog.py"` -> pass (18 passed / 0 failed; evidence: E:/Projects/AgentFlow/code/.agentsflower/tasks/.runtime/T-228.evidence/check-watchdog.log)
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` -> pass (63 passed / 0 failed; evidence: E:/Projects/AgentFlow/code/.agentsflower/tasks/.runtime/T-228.evidence/check-run-task.log)
- `git diff --check` -> pass (clean on the worktree and on `git diff a9df6e9..HEAD --check`)
Criteria:
- V-01: pass - evidence: independent reproduction on detached 3fc9bba: a real
  `run_task.py T-001 devin` launch persisted `"workerTimeout": null,
  "deadline": null`; the real `--watchdog` printed "runs unbounded ... nothing
  to enforce" and left the live worker running; `run_logged(timeout=None)`
  waited with no wall clock and `cmd_worker` passes the resolved None through
  (45 when configured); a real attempt whose persisted deadline passed was
  killed by `--watchdog` (status error, stopReason timeout, initiator
  watchdog, worker dead) - E:/Projects/AgentFlow/code/.agentsflower/tasks/.runtime/T-228.evidence/repro-launch.log (checks A, C),
  E:/Projects/AgentFlow/code/.agentsflower/tasks/.runtime/T-228.evidence/repro-bounds.log (run_logged + cmd_worker wiring)
- V-02: pass - evidence: `AGENTFLOW_WORKER_TIMEOUT=3` bounded a real attempt
  end to end (error/timeout, note "wall-clock timeout after 3s", persisted
  workerTimeout=3 + deadline); `AGENTFLOW_TASK_TIMEOUT=7200` with attempt 1
  3h old was refused by budget_stop ("duration budget exhausted", no new
  attempt); `0`, unset and invalid values disable each bound consistently and
  the task-duration remainder clamps a tighter attempt
  (repro-launch.log checks B, D; repro-bounds.log worker_bound/budget_stop matrix)
- V-03: pass - evidence: a record without the workerTimeout and deadline fields resolves the
  bounded `startedAt + bound` fallback (1200s default, still 1200s under
  `AGENTFLOW_WORKER_TIMEOUT=0`, 60s under `=60`) and the real watchdog killed
  that worker; only null/null records are reported+skipped; unreadable or
  half-missing bound fields fail closed locked (repro-bounds.log test_c and
  watchdog sweep)
- V-04: pass - evidence: attempt, identical-failure and tool-switch budgets still
  refuse; `--stop` stopped the unbounded worker (initiator cli, stopReason
  stopped); `--manual`/`--mark-finished` cycle works; nested launch refused;
  an unconfirmed-identity pid is never killed (task locked); manual and
  unexpired attempts untouched; the diff changes only time-limit machinery,
  its tests and docs, so the unchanged controls are covered by the green
  suite (repro-bounds.log, repro-launch.log check E, check-full-suite.log)
- V-05: pass - evidence: the .agentsflower/tools/run_task.py header, protocol Launching-workers
  items 2/6 and the GUIDE.md and GUIDE.ru.md bounded-worker paragraphs describe the unlimited default, the
  opt-in bound, null persistence and watchdog skip; no stale "never
  unbounded" or fixed-default (1200/4h/14400) claims in the edited files -
  the only remaining "never unbounded" hit is about probes and is accurate;
  Runtime-state section carries no bound claims; CHANGELOG.md 2.18.2 entry,
  .agentsflower/VERSION 2.18.2, AGENTS.md version line 2.18.2 and the dated
  2026-11-11 decisions.md entry with a bound-keeping migration note are
  present and in step
- V-06: pass - evidence: the full suite is green on this exact SHA
  (655 tests, 4 skipped), `git diff --check` is clean, and `git show --stat
  3fc9bba` touches exactly the 10 Allowed files - run_task.py,
  test_worker_watchdog.py, test_run_task.py, ai-handoff-protocol.md,
  decisions.md, VERSION, AGENTS.md, CHANGELOG.md, GUIDE.md, GUIDE.ru.md -
  only time-limit machinery and its docs/tests
New defects (outside the task):
- runbook/worker-recovery.md still documents the 1200s-era bounded setup
  (AGENTFLOW_WORKER_TIMEOUT=1200, every running attempt carrying
  workerTimeout/deadline) - stale after this change; the file was outside
  T-227's Allowed files (disclosed in the developer Result).
- RELEASE_NOTES.md mentions the enforced worker wall clock; it is a
  historical release note, flagged only for a docs sweep.
Cannot verify, needs:
- nothing - every criterion was reproduced on the exact `Verifies` SHA in a
  disposable fixture and seeded runtime records; no environment limits hit.
Proposed memory updates:
- Second T-227's known-issues proposal on the Windows watchdog
  descendant-survival flake; this independent full-suite run did NOT hit it
  (655 tests OK).
- Suggest a docs-sweep task for runbook/worker-recovery.md (and the
  RELEASE_NOTES.md wording) so the runbook describes the unlimited default.
