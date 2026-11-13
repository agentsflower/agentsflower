# T-350: Watchdog descendant-kill diagnosis (Stage 10 leaf of T-349)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-350-watchdog-kill-diagnosis
Worktree: E:/Projects/AgentFlow/worktrees/t-350-watchdog-kill-diagnosis
Resume: none

## Goal

Answer one question: when the failing watchdog test runs on this
Windows host, which mechanism lets the spawned descendant survive?
Confirmed failing on live `main`: `test_worker_watchdog.WorkerWatchdog
Tests.test_watchdog_enforces_the_persisted_deadline_and_releases_the_
lease` - "managed descendant survived the watchdog".

Exactly three candidate mechanisms, mapped to three observable facts:
- M-a: `_job_assign` (run_task.py ~632) silently fails at spawn ->
  `_job_terminate` (~671) opens no job. Observable: a job named
  `Local\AgentFlow-Worker-<pid>` exists or does not.
- M-b: the descendant is in the pre-kill `managed_tree` snapshot but
  with `start: None` -> identity guard ~826-833 skips it by design.
  Observable: the recorded `<pid>.managed.json` lists it or not, and
  with what start.
- M-c: `taskkill /T` ended the mid-tree parent before the snapshot
  enumerated the deeper level AND the job (M-a) is absent. Observable:
  descendant missing from the snapshot while alive.

Procedure (mechanical - the instrumentation is given):
1. Run the failing test in the task worktree; it fails in ~32s.
2. In the WORKTREE copy only (uncommitted), insert one print line at
   each of these three exact points in `run_task.py` `kill_tree` -
   write to stderr, prefix `T350:`:
   - after `tree = managed_tree(pid)` (~817): print `T350: tree=` +
     the returned list (or None).
   - after the `taskkill /T /F` run (~823): print `T350: job_active=`
     + `_job_active(pid)` result.
   - after `_job_terminate(pid)` (~834): print `T350: alive_after=`
     + `{m['pid']: alive(m['pid'], m['start']) for m in tree or []}`.
3. Re-run the failing test; capture the `T350:` lines into
   `.agentsflower/tasks/.runtime/T-350.evidence/probe.txt`.
4. Interpret: (a) descendant absent from `tree=` -> M-c (chain break
   before snapshot) or the snapshot raced; (b) descendant present
   with `start: null` -> M-b (identity guard skip); (c) descendant
   present with a start AND `job_active` falsy/None -> M-a (job
   missing); (d) `alive_after` shows a survivor with confirmed start
   -> the sweep's taskkill failed.
5. Report the observed mechanism in `Diagnosis:` with the captured
   lines. Then delete the instrumentation - `git diff` must show no
   source change. The artifact is the diagnosis + evidence only.

## Read first

- `.agentsflower/tools/run_task.py` `kill_tree` (~811-850),
  `_job_assign`/`_job_terminate` (~615-700), `managed_tree`,
  `pid_start`, `alive`
- `.agentsflower/tests/test_worker_watchdog.py` the failing test
  (~240-275)

## Allowed files

- `.agentsflower/tasks/.runtime/` (diagnostic evidence only)

## Do not touch

- ALL source files - `.agentsflower/tools/`, `.agentsflower/tests/` and
  every other tracked file stay untouched; the artifact is the
  diagnosis + evidence. Uncommitted instrumentation may exist in the
  worktree but must not appear in the diff.

## Acceptance criteria

- [ ] D-01: The failing test is reproduced and the Result's `Diagnosis:`
  section names which of M-a/M-b/M-c (or another, if none fits) is
  observed, with line-level evidence.
- [ ] D-02: Evidence under `.runtime/T-350.evidence/` reproduces the
  observed mechanism - the probe output or instrumented trace is
  committed there, not in source.
- [ ] D-03: The diagnosis is actionable - it names the function and
  control flow where the descendant escapes.
- [ ] D-04: No source change committed; `git diff` against base shows
  only `.runtime/` evidence and the task-file Result.

## Checks

- `git diff --check`

## Result
Outcome: completed
Change: f4a91ef1898c8410ce16e0ea96f264e6d292b783 on t-350-watchdog-kill-diagnosis (main commit carrying the 8 evidence files; worktree diagnosis commit 053ea9ad6cf92523c4c001225ccab5259af3f42e superseded - identical content, relocated to main per the endcheck main-folder rule; tester pair T-356/T-357 verified 053ea9a)
Files:
- .agentsflower/tasks/.runtime/T-350.evidence/README.md - evidence index
- .agentsflower/tasks/.runtime/T-350.evidence/run_probe.py - driver teeing launch() subprocess output so the T350: lines are observable
- .agentsflower/tasks/.runtime/T-350.evidence/probe.txt - instrumented passing run (full 5-member tree killed)
- .agentsflower/tasks/.runtime/T-350.evidence/probe_failrun.txt - verbatim instrumented failing run (2-member snapshot, survivor)
- .agentsflower/tasks/.runtime/T-350.evidence/job_probe.py / job_probe.txt - standalone proof the named job never persists on this host
- .agentsflower/tasks/.runtime/T-350.evidence/mini_repro.py / mini_repro.txt - deterministic escape: orphan absent from snapshot + no job survives kill_tree
Checks:
- `git diff --check` -> pass
Criteria:
- D-01: pass - test reproduced failing twice (~32s, "managed descendant survived the watchdog", watchdog rc=0); Diagnosis below names M-a+M-c with line-level evidence
- D-02: pass - probe traces, standalone probes and outputs committed under .agentsflower/tasks/.runtime/T-350.evidence/
- D-03: pass - escape point named: kill_tree's single pre-kill `managed_tree(pid)` snapshot (run_task.py ~816) plus the absent job backstop (`_job_terminate` ~837 opens nothing because `_job_assign` ~632-644 never leaves a queryable job on this host)
- D-04: pass - `git diff bf89cbc..HEAD` lists only the 8 evidence files; instrumentation reverted, worktree clean
Diagnosis:
- Observed mechanism: M-a + M-c jointly (M-b ruled out - every snapshot member carried a `start`; the survivor was never in `tree=`).
- M-a (constant on this host): `T350: job_active=None` at every kill_tree in all instrumented runs, and job_probe shows why - spawned processes are already inside the harness's job (`IsProcessInJob`=1); `AssignProcessToJobObject` returns success yet `Local\AgentFlow-Worker-<pid>` does not persist after CloseHandle (OpenJobObjectW -> 0, err 2). `_job_terminate` therefore opens nothing; the off-chain-orphan backstop is absent. Note this is not the "CreateJobObjectW failed" sub-case: assignment reports success and still leaves no job.
- M-c (fires in the failing run): the watchdog's `tree=` held only 2 of the real 5 managed members - the tool chain (worker python -> cmd -> python -c -> python c, plus conhosts) was still materializing when the snapshot ran. The deepest descendant spawned around/after the snapshot and left the chain before taskkill's own enumeration reached that level; it was never in the snapshot, never in `<pid>.managed.json`, never swept (guard needs a recorded member), and with no job it survived - invisible to leftover_processes (rc=0) and alive at the test's assert.
- Pass/fail is a coin flip on that window: 17 subsequent instrumented runs passed with a complete 5-member `tree=`; the fail needs the descendant to miss BOTH the snapshot and taskkill's own live enumeration. mini_repro shows the terminal condition deterministically: orphan absent from `managed_tree` + `job_active=None` -> survives kill_tree.
- Control flow to fix (T-351): `managed_tree(pid)` at run_task.py ~816 is a single pre-kill snapshot; descendants spawned or re-linked after it are invisible to `write_managed` (~818) and the identity sweep (~828-834). `_job_terminate` (~837) is the designed backstop but is a guaranteed no-op wherever `_job_assign` (~632-644) cannot detect the assignment not sticking - `_job_active` right after assignment would expose it.
Found, not fixed:
- Fixture artifact: `tool_version()` calls `fake-devin.cmd --version` (~406); the batch falls through to `body`, so every launch spawns a hidden sleeper tree that writes `wd-child.pid` and dies to run_capture's 15s timeout kill - the launch-internal kill_tree visible first in every probe run.
- The test is timing-flaky on this host (1 fail in ~19 runs after the first two); the survivor sleeps 120s and exits on its own.
Proposed memory updates:
- known-issues: on Windows hosts whose processes already sit in a job, `_job_assign` "succeeds" but leaves no queryable job - never rely on the job backstop; verify `_job_active` after assignment. Watchdog descendant-kill test is timing-flaky (snapshot vs tool-spawn race).
