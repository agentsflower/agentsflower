# T-351: Watchdog managed-descendant kill fix (Stage 10 leaf of T-349)

Role: developer
Tool: devin
Model: swe-2-max, effort=max
Stage: 10
Depends on: T-350
Independent check: tester
Branch: t-351-watchdog-descendant-fix
Worktree: E:/Projects/AgentFlow/worktrees/t-351-watchdog-descendant-fix
Resume: none

## Goal

Implement the fix for the Windows watchdog managed-descendant escape
diagnosed by T-350 (its Result pins which mechanism fires:
job-assignment failure, snapshot identity miss, or mid-kill chain
break). The guarantee: after `kill_tree(pid)` returns, every process
the worker managed - including descendants spawned before the snapshot
that are still the same identity - is dead, or is surfaced as a
confirmed survivor, never silently alive.

Constraints, pinned:
- Identity guards stay: a member whose start cannot be confirmed is
  never killed (reused-pid safety).
- `KILL_TIMEOUT` bound stays: a hung `taskkill` never wedges the kill.
- The `_job_*` job-object path stays best-effort but must no longer
  fail SILENTLY when the fix relies on it: record diagnosably when
  assignment/termination cannot run.
- POSIX `kill_tree` behavior unchanged (or provably equivalent).

The concrete change follows T-350's diagnosis - it reports one of:
- M-a (job missing): `_job_assign` failed silently at spawn. Fix
  shape: make `_job_assign` record diagnosably (attempt note or
  `.managed.json` field) when CreateJobObject/AssignProcessToJobObject
  fails, AND give `kill_tree` a second reach: re-run `descendants(pid)`
  + `managed_tree` once more AFTER `taskkill /T` returns, identity-
  check each still-alive member, kill confirmed ones individually -
  the sweep already does this, so the gap to close is exactly what
  T-350 observes.
- M-b (`start: None` in snapshot): the descendant was seen but
  unconfirmable. Fix shape: re-measure `pid_start` once at sweep time;
  if it becomes measurable and matches nothing (no recorded start to
  compare), the member stays protected - report it as survivor via
  `leftover_processes`; if the record had a start and it matches,
  kill it.
- M-c (descendant absent from snapshot): the parent died before the
  level was enumerated. Fix shape: take the `managed_tree` snapshot
  BEFORE `taskkill /T` (it already does - verify the ordering is not
  racy: snapshot must complete before any kill), plus the job-object
  terminate as the fallback reach; if `_job_assign` demonstrably
  never lands on this host, make the snapshot two-phase (immediate
  + one delayed re-scan within KILL_TIMEOUT).
Pick the smallest change that makes the failing test pass honestly.

## Read first

- `.agentsflower/tools/run_task.py` `kill_tree` (~811-850), `_job_*`
  (~615-700), `managed_tree`, `alive`, `leftover_processes`
- `.agentsflower/tests/test_worker_watchdog.py` the failing test and
  T-350's pinned diagnosis test

## Allowed files

- `.agentsflower/tools/run_task.py`
- `.agentsflower/tests/test_worker_watchdog.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] W-01: `test_watchdog_enforces_the_persisted_deadline_and_releases_
  the_lease` passes on this Windows host - the managed descendant no
  longer survives the watchdog.
- [ ] W-02: Identity guards intact: unconfirmed-start members and
  unbounded/manual attempts are never killed.
- [ ] W-03: `kill_tree` still terminates on a hung `taskkill` within
  `KILL_TIMEOUT`; no new unbounded waits.
- [ ] W-04: POSIX `kill_tree` path unchanged (or provably equivalent).
- [ ] W-05: Regression coverage exercises the diagnosed escape path.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_worker_watchdog.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
