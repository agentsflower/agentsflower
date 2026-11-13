# T-359: Review watchdog descendant-kill diagnosis (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-350 @ f4a91ef1898c8410ce16e0ea96f264e6d292b783
Independent check: none - independent reviewer

## Goal

Review-only verification of T-350's diagnosis artifact at the exact
SHA `f4a91ef1898c8410ce16e0ea96f264e6d292b783` on main itself (the artifact is main commit f4a91ef,
which carries the 8 evidence files; the worktree diagnosis commit
053ea9a was superseded - identical content relocated per the
endcheck main-folder rule). Do not modify anything - review the diagnosis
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
- Scope: `git show f4a91ef --stat` lists the 8 evidence
  files plus orchestrator bookkeeping (expected).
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
- [ ] R-05: The commit's non-evidence files are orchestrator
  bookkeeping only; no Result claim contradicts the captured
  outputs.

## Checks

- `git diff --check`

## Result
