# T-356: Verify watchdog descendant-kill diagnosis (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-350 @ 053ea9ad6cf92523c4c001225ccab5259af3f42e
Independent check: none - independent verifier

## Goal

Independently verify T-350's diagnosis artifact at the exact SHA
`053ea9ad6cf92523c4c001225ccab5259af3f42e` in a fresh detached
checkout and session. T-350 diagnosed why
`test_worker_watchdog...test_watchdog_enforces_the_persisted_deadline`
fails intermittently on this Windows host: (a) `_job_assign` reports
success yet `Local\AgentFlow-Worker-<pid>` never persists because
spawned processes already sit in the host harness's job
(`IsProcessInJob=1`) - so `_job_terminate` is always a no-op; (b)
`kill_tree`'s single pre-kill `managed_tree` snapshot misses a
descendant still materializing, which then escapes the sweep,
taskkill's own enumeration, and every backstop.

Procedure, fixed: (1) read the Result in the main folder task file
`.agentsflower/tasks/T-350-watchdog-kill-diagnosis.md`; (2) verify
the diff `bf89cbc..053ea9a` contains only the 8 files under
`.agentsflower/tasks/.runtime/T-350.evidence/`; (3) read
`README.md`, `probe_failrun.txt`, `job_probe.txt`, `mini_repro.txt`
and confirm each supports the claim its name makes; (4) run the
committed `mini_repro.py` yourself in the worktree on this host and
confirm it reproduces the terminal condition (orphan absent from
`managed_tree` + `job_active=None` + survives `kill_tree`); (5)
confirm the code anchors in `.agentsflower/tools/run_task.py`:
`managed_tree` call inside `kill_tree` (~line 816), `_job_assign`
(~632-644), `_job_terminate` (~837); (6) confirm no production or
test file was modified by the artifact.

Known-context note: the full suite has a PRE-EXISTING intermittent
failure on this host (the very defect this task diagnoses). Your
Checks do not include the suite; do not run it as a gate.

## Acceptance criteria

- [ ] V-01: The artifact diff is exactly the 8 evidence files under
  `.runtime/T-350.evidence/` - zero production/test/doc changes.
- [ ] V-02: `mini_repro.py` re-run on this host reproduces the
  diagnosed terminal condition (post-snapshot orphan survives
  `kill_tree`, `job_active=None`).
- [ ] V-03: `probe_failrun.txt` shows a real failing run: a partial
  `tree=` snapshot, a live survivor after the watchdog, watchdog
  rc=0.
- [ ] V-04: `job_probe.txt` proves `_job_assign` leaves no
  queryable job on this host (`IsProcessInJob=1`, assign returns
  success, `OpenJobObjectW` fails err 2).
- [ ] V-05: Named anchors exist at the cited locations in
  `run_task.py` (single pre-kill `managed_tree`, `_job_assign`,
  `_job_terminate`).

## Checks

- `python .agentsflower/tasks/.runtime/T-350.evidence/mini_repro.py`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python .agentsflower/tasks/.runtime/T-350.evidence/mini_repro.py` -> pass (exit 0; prints RESULT: ESCAPED, the diagnosed terminal condition; rerun output saved)
- `git diff --check` -> pass (exit 0, no output; worktree clean at detached HEAD 053ea9a)
Criteria:
- V-01: pass -- `git diff --name-status bf89cbc..053ea9a` lists exactly 8 added files, all under `.agentsflower/tasks/.runtime/T-350.evidence/` (README.md, job_probe.py/.txt, mini_repro.py/.txt, probe.txt, probe_failrun.txt, run_probe.py); zero production/test/doc changes; `git status --porcelain` empty, so no uncommitted instrumentation remains either evidence: .agentsflower/tasks/.runtime/T-356.evidence/T-356.diff_scope.txt
- V-02: pass -- re-ran committed mini_repro.py on this host: `pre-kill: G alive=True G_in_descendants=False`, `managed_tree=[]`, `job_active=None`, `post-kill: W alive=False G alive=True` -> `RESULT: ESCAPED - G survived kill_tree`; the post-snapshot orphan is invisible to the sweep and no job backstop exists, exactly the diagnosis evidence: .agentsflower/tasks/.runtime/T-356.evidence/T-356.mini_repro_rerun.txt
- V-03: pass -- real failing run: watchdog `T350: tree=` snapshot in the checked artifact's committed probe_failrun.txt (verbatim copy cited) holds only 2 members (37644, 65424) vs the 5-member tree in the passing probe.txt run; `alive_after` shows both recorded members dead yet the test FAILs with `assertFalse(alive(child_pid))` -> "managed descendant survived the watchdog" (live survivor after the watchdog); `--- launch ('T-001', '--watchdog') rc=0 ---` shows watchdog rc=0 evidence: .agentsflower/tasks/.runtime/T-356.evidence/T-356.probe_failrun-copy.txt
- V-04: pass -- `host process in a job: 1`, `spawned child in a job: 1` (IsProcessInJob=1); `manual AssignProcessToJobObject: 1 err: 0` (assign reports success); `OpenJobObjectW(Local\AgentFlow-Worker-<pid>) after _job_assign: 0 err: 2` and `_job_active(pid): None` -> no queryable job persists; control proves an unnamed job held open does retain its member and TerminateJobObject works evidence: .agentsflower/tasks/.runtime/T-356.evidence/T-356.job_probe-copy.txt .agentsflower/tasks/.runtime/T-356.evidence/T-356.job_probe_rerun.txt
- V-05: pass -- `tree = managed_tree(pid)` is the single pre-kill snapshot at run_task.py:816 inside kill_tree (def 811); `_job_assign` def at 632, body through ~644 (spawn call site 1977); `_job_terminate` def at 671, called at 835 inside kill_tree - the cited "~837" is off by 2 lines, within the "~" approximation; all named anchors exist and match the diagnosis's control-flow description evidence: .agentsflower/tasks/.runtime/T-356.evidence/T-356.anchors.txt
New defects (outside the task):
- None. Cosmetic note only: process-image names in probe.txt/mini_repro.txt render as mojibake (console codepage artifact in the probes' output), which does not affect the diagnosis or evidence content.
Cannot verify, needs:
- Nothing; all five criteria verified directly on this host at the Verifies SHA in a clean detached checkout.
Proposed memory updates:
- known-issues: adopt T-350's proposals - on hosts whose processes already sit in a job, `_job_assign` reports success yet leaves no queryable job (`_job_active`=None), so the job backstop cannot be relied on; verify `_job_active` after assignment. The watchdog descendant-kill test is timing-flaky on such hosts (snapshot vs tool-spawn race).
