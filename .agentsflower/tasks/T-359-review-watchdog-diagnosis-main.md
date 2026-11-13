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
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (clean; detached checkout of f4a91ef, empty diff)
Criteria:
- R-01: pass - M-a: job_probe.txt shows spawned child "in a job: 1", manual AssignProcessToJobObject=1 err 0, OpenJobObjectW(Local\AgentFlow-Worker-<pid>)=0 err 2 after both _job_assign and the manual replica, _job_active=None; M-c: probe_failrun.txt watchdog tree= holds 2 members vs the 5-member full tree in probe.txt, job_active=None, all recorded members dead, yet the test fails on "managed descendant survived the watchdog". No unsupported causal leap: the code proves absent-from-snapshot => never swept => no job backstop (mini_repro.txt confirms the terminal condition deterministically).
- R-02: pass - every member dict on every `T350: tree=` line in probe.txt (3+5 members) and probe_failrun.txt (3+2 members) carries a numeric 'start'; grep finds no `'start': None` anywhere in T-350.evidence; mini_repro.txt's `tree=[]` is vacuous. Evidence: .agentsflower/tasks/.runtime/T-359.evidence/T-359.review-checks.txt
- R-03: pass - run_task.py kill_tree: single pre-kill `tree = managed_tree(pid)` (line 815) built from the live parent-chain walk in descendants(); write_managed records only that snapshot (817); taskkill /T /F (819-821); the identity sweep iterates only `tree` members (826-833); `_job_terminate(pid)` (835) opens `Local\AgentFlow-Worker-<pid>` which _job_assign (632-645, CloseHandle right after AssignProcessToJobObject) leaves non-persistent on this host - exactly the named escape point.
- R-04: pass - tool_version (run_task.py:402-410) runs `[exe, "--version"]` under VERSION_TIMEOUT=15; the test's fake-devin.cmd (fake_devin at ~96-103 + fake_tool at ~31-39) guards only `%~1`=="auth" and `%~2`==probe-prompt, so `--version` falls through to `body %*` which spawns the sleeper descendant and writes wd-child.pid; run_capture's TimeoutExpired path (951-952) calls kill_tree(record=False) - matching the launch-internal kill_tree block that appears first under `launch ('T-001', 'devin')` in probe.txt.
- R-05: pass - `git show f4a91ef --stat` lists the 8 T-350.evidence files plus orchestrator bookkeeping only (T-356/T-357 evidence copies, T-356/T-357 task files, state/tasks.md); no source, tool or test file touched. No Result claim contradicts the captured outputs.
New defects (outside the task):
- none found in review scope.
Cannot verify, needs:
- Frequency claims ("test reproduced failing twice", "17 subsequent instrumented runs passed", "1 fail in ~19 runs") rest on uncommitted runs; only one failing and one passing trace are committed. Not contradicted, and the mechanism support does not depend on them.
Proposed memory updates:
- none. Note: T-350's Result already proposes a known-issues entry (job backstop unreliable when the host job pre-claims processes; watchdog test timing-flaky); this checkout's known-issues.md does not yet contain it - orchestrator's decision.
