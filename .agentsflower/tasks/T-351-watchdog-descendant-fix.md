# T-351: Watchdog managed-descendant kill fix (Stage 10 leaf of T-349)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-350
Independent check: tester
Branch: t-351-watchdog-descendant-fix
Worktree: E:/Projects/AgentFlow/worktrees/t-351-watchdog-descendant-fix
Resume: none

## Goal

Implement the fix for the Windows watchdog managed-descendant escape
diagnosed by T-350: a descendant that materializes around the single
pre-kill `managed_tree` snapshot escapes every kill reach. The
guarantee: after `kill_tree(pid)` returns, every process the worker
managed is dead, or is surfaced as a confirmed survivor via
`leftover_processes`, never silently alive.

Constraints, pinned:
- Identity guards stay: a member whose start cannot be confirmed is
  never killed (reused-pid safety).
- `KILL_TIMEOUT` bound stays: a hung `taskkill` never wedges the
  kill; the rescan adds no unbounded wait.
- POSIX `kill_tree` behavior unchanged (or provably equivalent).

T-350's confirmed diagnosis is in
`.agentsflower/tasks/T-350-watchdog-kill-diagnosis.md` (Result) and
`.agentsflower/tasks/.runtime/T-350.evidence/`: a descendant that
materializes around the single pre-kill `managed_tree` snapshot
escapes the sweep, taskkill's own enumeration, and the job backstop
(the job never persists on this host).

Required change in `kill_tree` (nt branch, after the recorded-member
sweep and `_job_terminate(pid)` at ~837) - a bounded post-kill
rescan:

- For each recorded member `m` of `tree` (and the root `pid`),
  enumerate `descendants(m["pid"])` - Windows keeps a dead parent's
  pid in each live process's ppid, so a post-snapshot escapee still
  links through dead ancestors to a recorded member.
- For every live pid found that is not a recorded member: if
  `pid_start` is measurable AND its start is not before the
  worker's recorded start, kill it with `taskkill /PID <pid> /F`
  under `KILL_TIMEOUT`; if identity is not confirmable, never kill
  it - report it via `leftover_processes` as a survivor.
- One rescan pass plus at most one short settle sleep inside
  `KILL_TIMEOUT`; no new unbounded waits.
2. Optional, in scope: `fake-devin.cmd` in
   `test_worker_watchdog.py` runs `body` even for `--version`
   probes (`tool_version()`), spawning a stray sleeper tree that
   writes the shared `wd-child.pid` - a fixture artifact the fix
   may tighten if it hardens the test honestly. The `_job_assign`
   silent no-op is likewise in scope to instrument, not required.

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
- [ ] W-05: Regression coverage exercises the diagnosed escape path
  (a descendant missed by the pre-kill snapshot is still killed or
  surfaced as a confirmed survivor; the T-350 `mini_repro` shape is
  the deterministic harness).

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_worker_watchdog.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
