# T-350 evidence - watchdog descendant-kill diagnosis

Reproduces and pins the mechanism behind
`test_worker_watchdog.WorkerWatchdogTests.test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease`
failing on this Windows host with "managed descendant survived the watchdog".

Files:

- `run_probe.py` - driver that runs the failing test and tees every `launch()`
  subprocess's captured stdout/stderr through, so `T350:` prints inside
  `kill_tree` (temporary uncommitted instrumentation in the worktree's
  `run_task.py`, since reverted) become observable; after the watchdog it
  reports the recorded descendant pid, its liveness and live parent chain.
- `probe_failrun.txt` - verbatim output of the failing instrumented run:
  the watchdog `tree=` snapshot holds only 2 of the real 5 managed members,
  `job_active=None` (no job), all recorded members die, the unrecorded
  descendant survives.
- `probe.txt` - passing instrumented run with the same
  probes plus name/ppid enrichment: a full 5-member tree
  (worker python -> conhost + cmd -> conhost + python -> python) is killed
  every member dead, `job_active=None` again. Also shows the launch-internal
  `kill_tree` of the `tool_version` (`fake-devin.cmd --version`) probe whose
  batch falls through to `body` and spawns its own descendant - killed by
  run_capture's 15s timeout (this is what races `wd-child.pid`).
- `job_probe.py` / `job_probe.txt` - standalone proof of M-a on this host:
  spawned children are already inside the host job (`IsProcessInJob=1`);
  `_job_assign` runs, `AssignProcessToJobObject` returns success, yet the
  named job `Local\AgentFlow-Worker-<pid>` does not persist after the handle
  closes (`OpenJobObjectW` -> 0, err 2). `_job_terminate` therefore opens
  nothing. Control: an unnamed job held open does keep the member and
  `TerminateJobObject` works - jobs function, the member just does not stay
  assigned under the harness's existing job.
- `mini_repro.py` / `mini_repro.txt` - deterministic form of the escape: a
  mid-tree process spawns a grandchild and exits before the kill; the
  grandchild is invisible to `managed_tree` (stale ppid), and with no job it
  survives `kill_tree`.
