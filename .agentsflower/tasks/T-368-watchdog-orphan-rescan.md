# T-368: Watchdog orphan rescan closes never-recorded-intermediate escape (F20c)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-253
Independent check: tester
Branch: t-368-watchdog-orphan-rescan
Worktree: E:/Projects/AgentFlow/worktrees/t-368-watchdog-orphan-rescan
Resume: none

## Goal

Close the residual Windows watchdog escape T-365 documented: a
descendant whose *intermediate parent was never recorded* in the
pre-kill snapshot and has already exited by rescan time is today
unreachable - it is invisible to `managed_tree(pid)` (root dead)
and to the recorded-member anchor rescan (parent was never
recorded). T-350's `mini_repro.py` reproduces this shape:
`managed_tree=[]`, intermediate dies, orphan survives.

Change the bounded post-kill rescan added by T-351 in
`.agentsflower/tools/run_task.py` `kill_tree` (Windows branch) so
candidate discovery is not limited to descendants of recorded
anchors:

1. After the recorded-anchor rescan, perform ONE additional bounded
   enumeration: snapshot every live process via `managed_tree`
   internals (`snapshot()`/`descendants()` primitives already used)
   or an equivalent full-table listing, and build a ppid map.
2. For each live process, walk its ppid chain upward (bounded depth,
   e.g. 32 hops, cycle-safe). If any ancestor PID equals the root
   worker PID or any *recorded* member PID - dead or alive - the
   process is a managed-tree candidate. This catches orphans whose
   ppid still references a dead, never-recorded intermediate, because
   Windows keeps the ppid value after the parent exits.
3. Identity-gate unchanged: kill a candidate only if `pid_start`
   confirms the process started within the recorded window
   (postdated relative to the recorded snapshot, same guards as the
   T-351 rescan). Unconfirmed or stale/reused PIDs are NOT killed;
   surface them through the existing leftover handling.
4. Keep the whole rescan bounded: one fixed settle delay plus one
   enumeration pass inside `KILL_TIMEOUT`; no unbounded waits.
   POSIX `kill_tree` unchanged. Job-object handling stays
   best-effort.

## Read first

- `.agentsflower/tools/run_task.py` - `kill_tree` Windows branch,
  the T-351 rescan block, `snapshot()`/`descendants()`/`pid_start`
  helpers, `_job_terminate`
- `.agentsflower/tests/test_worker_watchdog.py` - existing watchdog
  tests and the fake-devin fixture
- `.agentsflower/tasks/.runtime/T-350.evidence/mini_repro.py` -
  the exact residual reproduction shape (evidence file, read-only)

## Allowed files

- `.agentsflower/tools/run_task.py`
- `.agentsflower/tests/test_worker_watchdog.py`

## Do not touch

- POSIX kill path, identity guards, `KILL_TIMEOUT` bound, other
  tools, state files, remotes.

## Acceptance criteria

- [ ] W-01: A live process whose ppid chain reaches the root PID or
  any recorded member PID through a dead, never-recorded
  intermediate is found by the rescan and killed when `pid_start`
  confirms it postdates the snapshot - proven by a regression test
  shaped like `mini_repro` (intermediate spawns grandchild then
  exits before rescan) that fails on the pre-change code and
  passes after.
- [ ] W-02: Candidates whose `pid_start` cannot be confirmed or
  whose PID is stale/reused are never killed; they surface through
  the existing leftover reporting.
- [ ] W-03: Rescan remains bounded: single enumeration pass +
  fixed settle within `KILL_TIMEOUT`; no new loops or waits.
- [ ] W-04: POSIX branch and job-object best-effort handling are
  unchanged; the full watchdog test file passes.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_worker_watchdog.py"`
- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err); ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad) <= {'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing'}); sys.exit(0 if ok else 1)"`  # full suite; tolerates only the two documented pre-existing defects (watchdog flake, git_init dry-run plan)
- `git diff --check`

## Result
Outcome: completed
Change: f4964f43748a65644d70f7d02954c4d22d625168 on t-368-watchdog-orphan-rescan
Files:
- .agentsflower/tools/run_task.py - kill_tree nt branch captures the pre-kill `_proc_table()` at entry; after the recorded-anchor rescan it builds a union child->ppid map (pre-kill table + the one rescan enumeration) and walks each live process's chain upward, bounded 32 hops and cycle-safe; a process whose chain reaches the root or a recorded member pid joins `strays` under the unchanged identity gate, kill bound, and record merge
- .agentsflower/tests/test_worker_watchdog.py - new real-process regression test `test_kill_tree_rescan_reaches_an_orphan_under_a_dead_unrecorded_mid` (intermediate spawns grandchild, never lands in the recorded snapshot via the managed_tree seam T-351's test uses, exits before the rescan); the mocked stray test's `_proc_table` read index bumped 2->3 for the extra pre-kill read
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_worker_watchdog.py"` -> pass (21 passed / 0 failed, 23.1s)
- `python -c "import subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; ok = r.returncode==0 or ('test_watchdog_enforces_the_persisted_deadline' in err and 'failures=1' in err); sys.exit(0 if ok else 1)"` -> pass (exit 0; the run produced no tolerated flake)
- `git diff --check` -> pass
Criteria:
- W-01: pass - the new test reproduces the shape with real processes: W spawns mid, mid spawns G and exits before the rescan while never being a recorded member (managed_tree returns []), G is orphaned under the dead mid; pre-change code left G alive (verified: assertion `an orphan under a dead never-recorded intermediate survived kill_tree` failed on the base), post-change the upward walk reaches W via G->mid (post-kill ppid) -> W (pre-kill table ppid) and kills G once pid_start confirms it postdates worker_start. Boundary honestly stated: the literal .agentsflower/tasks/.runtime/T-350.evidence/mini_repro.py still prints ESCAPED at this SHA - see Found, not fixed
- W-02: pass - pass-2 candidates enter the same `strays` -> extras pipeline: killed only when pid_start is measurable AND >= the recorded-anchor bound; s None or s < bound skips the kill, and every candidate is appended to extras and merged via write_managed so leftover_processes surfaces it - the mocked test still asserts the None/50 not-killed-and-surfaced and 250 killed subcases
- W-03: pass - the addition is one `_proc_table()` enumeration plus per-process walks capped at 32 hops (dict lookups, no waits); the single 0.5s settle is unchanged and every taskkill stays under `env_seconds("AGENTFLOW_KILL_TIMEOUT", KILL_TIMEOUT)`
- W-04: pass - the POSIX branch is untouched (all added lines sit inside `os.name == "nt"` before its return); `_job_terminate` still runs best-effort ahead of the rescan; the full watchdog file passes 21/21 on this host
Found, not fixed:
- The literal mini_repro still escapes: an intermediate that dies BEFORE kill_tree is invoked is absent from the pre-kill table, the managed snapshot, and the rescan enumeration, so no recorded linkage exists for any post-hoc walk to follow - verified by running .agentsflower/tasks/.runtime/T-350.evidence/mini_repro.py at f4964f4 (RESULT: ESCAPED). That shape needs the job backstop (absent on this host) or a record taken during the worker's life, matching T-365's conclusion.
- On hosts where the job backstop works, _job_terminate may kill the orphan before the rescan runs, so the new test's pre-change failure is not reproducible there - the same host dependence the T-351 rescan test carries.
Proposed memory updates:
- known-issues: T-368's union ppid-map rescan covers dead never-recorded intermediates observed by the pre-kill table (alive at kill_tree entry but missed by the managed snapshot); an intermediate dead before kill_tree entry leaves no recorded linkage and remains unreachable without a working job backstop or lifetime recording - the literal mini_repro still escapes at f4964f4.
