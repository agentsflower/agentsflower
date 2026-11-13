# T-357: Review watchdog descendant-kill diagnosis (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-350 @ 053ea9ad6cf92523c4c001225ccab5259af3f42e
Independent check: none - independent reviewer

## Goal

Review-only verification of T-350's diagnosis artifact at the exact
SHA `053ea9ad6cf92523c4c001225ccab5259af3f42e` in a fresh detached
checkout and session. Do not modify anything - review the diagnosis
for soundness, evidence adequacy and honesty.

Read the Result in `.agentsflower/tasks/T-350-watchdog-kill-diagnosis.md`
then walk each committed evidence file under
`.agentsflower/tasks/.runtime/T-350.evidence/` and check the named
claim mechanically:

- `README.md` - index consistent with the 7 sibling files present.
- `probe_failrun.txt` - contains a `T350:` line showing a `tree=`
  snapshot smaller than the managed chain, `job_active=None`, and a
  still-alive survivor after the watchdog returns.
- `probe.txt` - the contrasting passing run (full tree, all killed).
- `job_probe.py` + `job_probe.txt` - script output shows
  `IsProcessInJob=1`, `AssignProcessToJobObject` success, then
  `OpenJobObjectW` error 2 for `Local\AgentFlow-Worker-<pid>`.
- `mini_repro.py` + `mini_repro.txt` - output shows a live process
  absent from `managed_tree` surviving `kill_tree`.
- `run_probe.py` - read-only driver; nothing hidden in it.

Then confirm each claim mechanically (a checklist, not open-ended
judgment - report `fail` only on a concrete contradiction you can
cite, or `partial` with the specific gap):

- M-a support: `job_probe.txt` shows the three named facts
  (`IsProcessInJob=1`, assign success, `OpenJobObjectW` err 2).
- M-c support: `probe_failrun.txt` shows the partial `tree=` and
  the survivor.
- M-b rule-out: every `tree=` member line in both probe files
  carries a `start` value.
- Escape point: in `.agentsflower/tools/run_task.py` `kill_tree`,
  `managed_tree(pid)` runs once before `taskkill /T`; the identity
  sweep only iterates recorded members; `_job_terminate` opens the
  named job `_job_assign` may never have persisted.
- Fixture note: in `.agentsflower/tests/test_worker_watchdog.py`,
  `tool_version()` invokes `fake-devin.cmd --version` and the batch
  falls through to `body` (check the batch's argument handling).
- Scope: `git diff bf89cbc..HEAD --stat` lists only the 8 evidence
  files.
- No Result claim contradicts the captured outputs you read.

## Acceptance criteria

- [ ] R-01: Mechanism claims M-a + M-c are each supported by named
  evidence; no unsupported causal leap.
- [ ] R-02: M-b rule-out is justified by the evidence (every
  snapshot member carried a `start`).
- [ ] R-03: Escape-point attribution matches the real code paths in
  `run_task.py` `kill_tree`.
- [ ] R-04: Fixture finding verified against `test_worker_watchdog.py`
  `fake-devin.cmd`/`tool_version()` code (fail-closed review of the
  claim, not of a fix).
- [ ] R-05: Diff contains only the 8 evidence files; no Result
  claim contradicts the captured outputs.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (clean, no output)
Criteria:
- R-01: pass - M-a: job_probe.txt lines 7-8 show IsProcessInJob=1 (host + spawned child), line 11 shows AssignProcessToJobObject=1 err=0 for the identical manual sequence, lines 9/12 show OpenJobObjectW -> 0 err 2 for the named jobs after CloseHandle; control lines 13-15 show an unnamed job does hold the member and TerminateJobObject works. M-c: probe_failrun.txt line 17 shows the watchdog tree= holding only 2 members (vs the 5-member tree in the passing probe.txt line 15), line 18 job_active=None, line 19 all recorded members dead, and lines 23-30 the FAIL "managed descendant survived the watchdog" = a live unrecorded survivor. mini_repro.txt deterministically repeats the terminal condition (managed_tree=[], job_active=None, G survives). No unsupported causal leap in the mechanism claims.
- R-02: pass - all 13 'pid'/'start' member entries across the four tree= lines in probe_failrun.txt and probe.txt carry a numeric start; grep for 'start': None/null finds none; the survivor was absent from tree= entirely evidence: .agentsflower/tasks/.runtime/T-357.evidence/T-357.t357_checks.txt
- R-03: pass - run_task.py kill_tree (line 811): managed_tree(pid) runs once at line 816 before taskkill /PID /T /F at line 820; the identity sweep at lines 828-834 iterates only `tree or []` members with `m["start"] is not None` guard; _job_terminate at line 835 opens _job_name(pid) via OpenJobObjectW (line 676); _job_assign runs at spawn (line 1977) and discards the assign result (line 643), so a non-persisting job leaves _job_terminate a no-op - exactly the named escape point
- R-04: pass - tool_version (run_task.py:402) calls run_capture([exe, "--version"], 15s) at line 406; the watchdog test's fake-devin.cmd (test_worker_watchdog.py:247) guards only %~1=="auth" and %~2==probe-phrase, so `--version` falls through to `body`, which spawns the sleeper tree and writes wd-child.pid; run_capture's timeout kill calls kill_tree (line 952), matching the launch-internal kill_tree seen first in probe.txt lines 6-10
- R-05: pass - `git diff bf89cbc..HEAD --stat` lists only the 8 T-350.evidence files (293 insertions, nothing else); every Result claim checked against the captured outputs is consistent. Note: the ancillary counts "reproduced failing twice" and "17 subsequent instrumented runs passed" are not independently reproduced in the committed evidence files, but nothing captured contradicts them and they carry no causal weight evidence: .agentsflower/tasks/.runtime/T-357.evidence/T-357.t357_checks.txt
New defects (outside the task):
- none
Cannot verify, needs:
- The two ancillary run-count claims above (only one failing run and one passing run are committed); they do not affect any criterion.
Proposed memory updates:
- none (the developer already proposed the known-issues entries; review agrees they are supported by the evidence)
