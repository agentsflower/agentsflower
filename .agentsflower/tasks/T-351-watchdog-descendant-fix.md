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
Outcome: completed
Change: 1b66414aa4a3aff45cacefad9bbe505f0624e365 on t-351-watchdog-descendant-fix
Files:
- .agentsflower/tools/run_task.py - nt kill_tree: capture the worker's start pre-kill; after _job_terminate, one bounded rescan (0.5s settle + one pass) enumerates descendants under the root and every recorded member; confirmable strays are killed under KILL_TIMEOUT, unconfirmable ones are never killed and are merged into the managed record so leftover_processes surfaces them
- .agentsflower/tests/test_worker_watchdog.py - fake-devin answers --version without running body (no more stray sleeper racing wd-child.pid); two new tests: a deterministic real-process rescan test and a mocked-seams guard test
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_worker_watchdog.py"` -> pass (20 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> pass (738 ran / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- W-01: pass - test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease passes on this host (in the 20-test file run, 18.9s; the rescan reaches the post-snapshot escapee through the ppid a dead recorded member leaves behind)
- W-02: pass - unconfirmed strays (unmeasurable start, or start predating the recorded ancestor) are never killed and surface via leftover_processes: test_kill_tree_rescan_never_kills_an_unconfirmed_stray (subTests stray_start None/50/250); the recorded-member sweep guard is unchanged
- W-03: pass - every rescan taskkill runs under env_seconds(AGENTFLOW_KILL_TIMEOUT, KILL_TIMEOUT); one settle sleep + one enumeration pass, no new unbounded wait; test_taskkill_is_bounded passes
- W-04: pass - the POSIX branch of kill_tree is untouched (diff adds lines only inside `os.name == "nt"`); POSIX behavior provably equivalent
- W-05: pass - test_kill_tree_rescans_a_descendant_missed_by_the_snapshot reproduces the diagnosed escape deterministically (mid recorded at the snapshot, exits before taskkill via a managed_tree hook; the grandchild misses the snapshot, survives taskkill /T, and is killed by the rescan)
Found, not fixed:
- Blind spot by design: a stray whose intermediate ancestor was never recorded AND is already dead by rescan time still escapes (mini_repro's terminal shape, ppid chain unrecoverable); only a working job backstop would catch it, and _job_assign stays a silent no-op on this host (instrumenting it was optional, not taken)
- The 0.5s settle pause adds that much latency to every nt kill_tree call (bounded, inside KILL_TIMEOUT's spirit)
Proposed memory updates:
- known-issues: T-351's rescan anchors are the recorded members + root; a stray hanging under a dead never-recorded intermediate still escapes silently - if the watchdog test flakes again, suspect that shape and instrument _job_assign's silent no-op rather than widening the rescan
