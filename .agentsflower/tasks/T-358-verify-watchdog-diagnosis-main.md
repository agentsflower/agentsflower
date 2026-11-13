# T-358: Verify watchdog descendant-kill diagnosis (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-350 @ f4a91ef1898c8410ce16e0ea96f264e6d292b783
Independent check: none - independent verifier

## Goal

Independently verify T-350's diagnosis artifact at the exact SHA
`f4a91ef1898c8410ce16e0ea96f264e6d292b783` on main itself (the artifact is main commit f4a91ef,
which carries the 8 evidence files; the worktree diagnosis commit
053ea9a was superseded - identical content relocated per the
endcheck main-folder rule). T-350 diagnosed why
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
commit f4a91ef contains the 8 files under
`.agentsflower/tasks/.runtime/T-350.evidence/` and that their
content matches the checked claims (the commit also carries
orchestrator bookkeeping - task files and ledger - which is
expected and out of scope for the diagnosis check); (3) read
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

- [ ] V-01: Commit f4a91ef contains exactly the 8 evidence files
  under `.runtime/T-350.evidence/` (README, job_probe.py/.txt,
  mini_repro.py/.txt, probe.txt, probe_failrun.txt, run_probe.py);
  no production/test/doc code changes hide in the commit.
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
