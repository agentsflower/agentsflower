# T-349: Watchdog managed-descendant kill (Stage 10 unblock leaf)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-349-watchdog-descendant-kill
Worktree: E:/Projects/AgentFlow/worktrees/t-349-watchdog-descendant-kill
Resume: none

## Goal

On Windows, the watchdog's `kill_tree` in `.agentsflower/tools/run_task.py`
(~811-835) fails to kill a worker's *spawned* descendant. The failure is
reproducible on this host and already confirmed at base `cdd0683` in a
pristine `git archive` checkout by T-279's worker (attempt 4, Result
"Found, not fixed") and again by the Orchestrator on live `main`
(`test_worker_watchdog.WorkerWatchdogTests.test_watchdog_enforces_the_
persisted_deadline_and_releases_the_lease` - "managed descendant
survived the watchdog").

Candidate mechanisms, ALL reachable from the code (diagnose which one
fires on this host first - the Result must state the observed one):

- M-a (job escape): `_job_assign` (~632) is best-effort - if
  `CreateJobObjectW`/`AssignProcessToJobObject` fails at spawn, there
  is no job and `_job_terminate` (~671) is a silent no-op, leaving
  the descendant to rely solely on taskkill+the identity sweep.
- M-b (snapshot miss): `managed_tree` (~615) snapshots
  `descendants(pid)` pre-kill; if the descendant's `pid_start` (~455)
  returns None (OpenProcess/GetProcessTimes failure), the member is
  skipped by the identity guard at ~826-833 by design.
- M-c (mid-kill chain break): `taskkill /T` ends a mid-tree parent
  before enumerating that level (comment ~824), so the deeper
  descendant leaves the chain; if it also escapes the job (M-a) it
  survives.

Diagnosis, pinned: reproduce the failing test in the task worktree,
instrument locally (temporary prints or a small probe script - not
committed) to observe (a) whether `_job_assign` succeeded for the
worker pid, (b) whether the descendant appears in `managed_tree`'s
pre-kill snapshot and with what `start`, (c) whether `_job_terminate`
opened a real job. State findings in the Result under `Diagnosis:`.

This task: make `kill_tree`'s managed-descendant guarantee hold on
Windows - after `kill_tree(pid)` returns, every process the worker
managed (including descendants spawned before the snapshot that are
still the same identity) is dead, OR is reported as a confirmed
survivor (not silently alive). Keep every existing identity guard:
a member whose start cannot be confirmed is never killed (reused-pid
safety). The fix may ensure job assignment actually lands (with a
diagnosable record when it cannot), re-enumerate the tree post-kill,
or widen the managed-tree snapshot - whichever keeps the identity
contract. Do not weaken the W-02 guards or the `KILL_TIMEOUT` bound.

## Read first

- `.agentsflower/tools/run_task.py` `kill_tree` (~811-850),
  `managed_tree`, `write_managed`, `alive`, `_job_terminate`,
  `leftover_processes`
- `.agentsflower/tests/test_worker_watchdog.py` the failing test
  (~240-275) and adjacent watchdog tests

## Allowed files

- `.agentsflower/tools/run_task.py`
- `.agentsflower/tests/test_worker_watchdog.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] W-01: `test_watchdog_enforces_the_persisted_deadline_and_releases_
  the_lease` passes on this Windows host - the managed descendant no
  longer survives the watchdog.
- [ ] W-02: Identity guards intact: a pid whose start cannot be
  confirmed is still never killed; an unbounded/manual attempt is
  still never stopped.
- [ ] W-03: `kill_tree` still terminates on a hung `taskkill` within
  `KILL_TIMEOUT`; no new unbounded waits.
- [ ] W-04: POSIX `kill_tree` path unchanged (or provably equivalent).
- [ ] W-05: Regression coverage executes the spawned-descendant case;
  the fix is exercised at least once per depth level the test claims.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_worker_watchdog.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
