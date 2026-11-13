# T-365: Review watchdog descendant-kill fix (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-351 @ 1b66414aa4a3aff45cacefad9bbe505f0624e365
Independent check: none - independent reviewer

## Goal

Review-only verification of T-351's artifact at the exact SHA
`1b66414aa4a3aff45cacefad9bbe505f0624e365` in a fresh detached
checkout and session. Do not modify anything - review the fix for
correctness, safety and honesty.

Read the diff `git show 1b66414aa4a3aff45cacefad9bbe505f0624e365`
plus T-350's diagnosis
(`.agentsflower/tasks/T-350-watchdog-kill-diagnosis.md` Result and
`.agentsflower/tasks/.runtime/T-350.evidence/`), and judge
mechanically:

- Does the rescan actually close the diagnosed escape: a
  descendant missed by the pre-kill `managed_tree` snapshot that
  still has a ppid link to a RECORDED member (or the root) is
  found after `taskkill /T`? Trace the code path.
- Identity safety: the kill decision requires a measurable
  `pid_start` AND start >= the recorded ancestor bound (or
  equivalent); anything else is never killed and lands in the
  managed record for `leftover_processes`. Check the bound logic
  - is the comparison the right direction, per-recorded-member?
- Bounds: every taskkill under `KILL_TIMEOUT`; settle sleep +
  single pass; no unbounded wait introduced.
- The documented residual blind spot (stray under a dead
  never-recorded intermediate still escapes) - is that honestly
  disclosed, and does the Result's own "Found, not fixed" match
  the contract's guarantee wording?
- POSIX branch untouched; `fake-devin --version` fix correct.
- The two new tests assert the claimed behaviors (read the
  asserts).
- Any Result claim overstated vs the code.

## Acceptance criteria

- [ ] R-01: Rescan reaches post-snapshot escapees via ppid links
  through recorded members; the mechanism matches T-350's
  diagnosis.
- [ ] R-02: Kill guard is correct and conservative - no path can
  kill an unconfirmable or pre-existing process.
- [ ] R-03: KILL_TIMEOUT bounds preserved; no unbounded waits.
- [ ] R-04: POSIX untouched; fixture hardening correct; new tests
  assert real behavior.
- [ ] R-05: Residual blind spot disclosed honestly; no Result
  claim contradicts the code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (clean worktree at the exact Verifies SHA 1b66414aa4a3aff45cacefad9bbe505f0624e365, detached; the commit's own diff is also whitespace-clean)
Criteria:
- R-01: pass - after taskkill /T, the recorded-member sweep and _job_terminate, the rescan iterates anchors = root pid + every recorded member pid and runs descendants() on each (run_task.py 877-905); a stray whose ppid is a dead recorded member is found because Windows keeps the dead parent's pid in live ppids - exactly T-350's M-c mechanism. Empirical: test_kill_tree_rescans_a_descendant_missed_by_the_snapshot passes on this host (real process chain: mid recorded at a held-open snapshot, exits before taskkill; grandchild missed by the snapshot, found via mid's anchor, killed) inside a 20/20 file run. evidence: .agentsflower/tasks/.runtime/T-365.evidence/T-365.rescan_lines.txt .agentsflower/tasks/.runtime/T-365.evidence/T-365.watchdog_tests.txt .agentsflower/tasks/.runtime/T-365.evidence/T-365.checks.txt
- R-02: pass - the guard kills iff stray pid_start is measurable AND a bound exists AND stray_start >= bound, where bound = max start over the anchors the stray links under; direction verified: a stale-ppid/reused-pid process must have spawned before its supposed parent existed -> stray_start < bound -> never killed; unmeasurable stray start or all-None anchor starts -> recorded, not killed. Mocked test asserts all three subcases (None, 50<bound, 250>=bound) plus leftover_processes surfacing and the managed-record merge; killed strays are recorded too, staying findable by identity. One theoretical residue documented under New defects; the contracted per-recorded-member bound is correctly implemented. evidence: .agentsflower/tasks/.runtime/T-365.evidence/T-365.new_tests.txt .agentsflower/tasks/.runtime/T-365.evidence/T-365.watchdog_tests.txt
- R-03: pass - all three taskkill invocations run under timeout=env_seconds(AGENTFLOW_KILL_TIMEOUT, KILL_TIMEOUT=30); the rescan adds exactly one fixed 0.5s settle sleep plus one enumeration pass; descendants/_proc_table/pid_start are bounded syscalls; no unbounded wait introduced (the +0.5s latency is disclosed in the checked Result). test_taskkill_is_bounded passes in the 20/20 run. evidence: .agentsflower/tasks/.runtime/T-365.evidence/T-365.rescan_lines.txt
- R-04: pass - the POSIX branch is byte-identical (the diff adds lines only inside `os.name == "nt"` before its return); the fake-devin fixture now answers `--version` cheaply in both .cmd and .sh before the probe/body lines, so tool_version() gets "fake-devin 1.0" rc=0 and no sleeper tree races wd-child.pid (matches T-350's fixture-artifact finding); the two new tests assert the claimed behaviors - asserts read, plus 20/20 pass on this host. A POSIX-runner portability error in the new mocked test is filed under New defects, not a false assertion. evidence: .agentsflower/tasks/.runtime/T-365.evidence/T-365.new_tests.txt .agentsflower/tasks/.runtime/T-365.evidence/T-365.watchdog_tests.txt
- R-05: pass - the residual blind spot is real and honestly disclosed: re-running T-350's mini_repro at the verified SHA still escapes kill_tree (managed_tree=[], dead never-recorded intermediate, job_active=None -> "ESCAPED"), matching the checked Result's "Found, not fixed" wording; the contract's "never silently alive" guarantee is scoped by that disclosure, and no Result line overstates the code (bounds, anchor set and +0.5s latency all verified). Only loose spot is a test docstring calling its recorded-member shape "the diagnosed mini_repro escape shape" while mini_repro's unrecorded-intermediate shape still escapes - noted below, Result-level honesty intact. evidence: .agentsflower/tasks/.runtime/T-365.evidence/T-365.mini_repro.txt
New defects (outside the task):
- POSIX-runner regression in the new mocked test: test_kill_tree_rescan_never_kills_an_unconfirmed_stray lacks the os.name != "nt" skip the sibling test has; under its own patched os.name, the None/50 subTests reach leftover_processes -> _job_active -> ctypes.windll -> AttributeError on POSIX (the killed 250 subTest does not reach it). Same fragility class as the pre-existing test_taskkill_is_bounded (T-080, c7cc37b); one skip line or a _job_active patch fixes it. Green on this Windows host; only POSIX runners error.
- Test docstring overstatement: the rescan test calls its shape "the diagnosed mini_repro escape shape", but actual mini_repro orphans the grandchild under a dead NEVER-recorded intermediate - the disclosed residual the rescan cannot reach. The test exercises the recorded-member variant of the escape; the checked Result itself does not make this claim.
- Theoretical bound looseness: a stray reached only through a live confirmed stray is bounded by the recorded anchor's start, not the intermediate stray's start; a stale-ppid child of a previously held instance of that stray's pid falling in (anchor.start, stray.start) could be killed though not ours. Requires pid reuse inside the kill window; the contracted anchor-bound mechanism is faithfully implemented - candidate hardening for a later task.
Cannot verify, needs:
- Whether the real observed flake is structurally closed: T-350's probe lists the 2 recorded member pids but not the survivor's ppid, so it cannot be shown whether the real escapee linked through a recorded member (fixed) or a dead never-recorded one (still escapes). W-01 is verified only empirically - the test passed here, but the disclosed residual can still flake the same test on this host.
Proposed memory updates:
- known-issues: T-351's rescan covers strays under dead RECORDED members only; T-350's mini_repro still escapes at 1b66414 (re-verified by T-365) - the dead never-recorded intermediate shape needs a working job backstop or is out of reach. POSIX-runner portability: the new rescan test joins test_taskkill_is_bounded in erroring under ctypes.windll on POSIX; give both an os.name guard when the POSIX suite is repaired.
