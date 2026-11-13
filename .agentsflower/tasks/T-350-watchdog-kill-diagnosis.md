# T-350: Watchdog descendant-kill diagnosis (Stage 10 leaf of T-349)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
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

Procedure:
1. Run the failing test in the task worktree; it fails in ~32s.
2. Instrument (temporary, uncommitted) or probe: at kill time record
   (a) whether `_job_assign` returned a usable job for the worker pid,
   (b) the exact `managed_tree`/`write_managed` snapshot contents for
   the descendant, (c) whether `TerminateJobObject` ran on a real job.
3. Report which mechanism was observed in `Diagnosis:` with
   line-level evidence; save probe output under
   `.agentsflower/tasks/.runtime/T-350.evidence/`.
4. Commit NOTHING to source. The artifact is the diagnosis + evidence
   only; T-351 writes the fix and any regression test.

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
