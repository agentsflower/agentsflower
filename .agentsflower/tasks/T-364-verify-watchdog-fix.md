# T-364: Verify watchdog descendant-kill fix (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-351 @ 1b66414aa4a3aff45cacefad9bbe505f0624e365
Independent check: none - independent verifier

## Goal

Independently verify T-351's artifact at the exact SHA
`1b66414aa4a3aff45cacefad9bbe505f0624e365` in a fresh detached
checkout and session. T-351 fixed the Windows watchdog
managed-descendant escape (T-350 diagnosis: M-a job never persists
+ M-c single pre-kill snapshot misses a materializing descendant):
`kill_tree`'s nt branch now runs one bounded post-kill rescan
enumerating `descendants()` under the root and every recorded
member; confirmable strays are killed under `KILL_TIMEOUT`,
unconfirmable ones surface via `leftover_processes`. It also
hardened `fake-devin` in `test_worker_watchdog.py` so `--version`
no longer falls through to `body`, and added two tests.

Procedure, fixed: (1) read the diff and the Result's claims; (2)
run the watchdog test file; (3) run the FULL suite - the
previously-failing
`test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease`
must now pass at this SHA (report honestly if it still flakes);
(4) read the rescan code: confirm it enumerates descendants under
root AND each recorded member, uses `pid_start` identity guards
(kill only when start is measurable and not before the recorded
ancestor bound), runs every taskkill under `KILL_TIMEOUT`, and
merges unconfirmable strays into the managed record for
`leftover_processes`; (5) confirm the POSIX branch is untouched;
(6) confirm `fake-devin --version` no longer runs `body`.

## Acceptance criteria

- [ ] V-01: The previously-failing watchdog test passes at this
  SHA, and the full suite reports zero failures (or honestly
  reports only a still-present flake - never a false pass).
- [ ] V-02: Rescan covers root + every recorded member; identity
  guards match the contract (measurable `pid_start`, start not
  before the recorded ancestor); unconfirmable strays are never
  killed, surfaced via `leftover_processes`.
- [ ] V-03: No new unbounded wait - every kill under
  `KILL_TIMEOUT`, at most one settle sleep + one pass.
- [ ] V-04: POSIX `kill_tree` path unchanged.
- [ ] V-05: The two new tests exercise the diagnosed escape
  deterministically and the never-kill-unconfirmed guard;
  `fake-devin --version` no longer spawns the stray sleeper.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_worker_watchdog.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_worker_watchdog.py"` -> pass (20 passed / 0 failed, 19.2s)
- `python -m unittest discover -s .agentsflower/tests` -> pass (738 ran / 0 failed, 6 skipped, 451.2s)
- `git diff --check` -> pass (exit 0, clean; commit-scoped `git diff HEAD^ HEAD --check` also clean)
Criteria:
- V-01: pass - test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease passed at SHA 1b66414 inside the 20-test file run and the full suite reported zero failures (738 ran / 0 failed / 6 skipped, not a masked flake); evidence: .agentsflower/tasks/.runtime/T-364.evidence/T-364.watchdog-tests.txt , .agentsflower/tasks/.runtime/T-364.evidence/T-364.full-suite.txt
- V-02: pass - rescan at run_task.py kill_tree nt branch: anchors = root pid + every recorded member, descendants() enumerated under each anchor; a stray is killed only when pid_start(d) is measurable and >= bound (max recorded start over the anchors it hangs under, i.e. start not before the recorded ancestor); s None / bound None / s < bound continue before the kill; every stray is appended to extras and write_managed(pid, tree + extras) merges it so leftover_processes surfaces unconfirmed strays (mocked test asserts stray 202 in strays and read_managed(99)[202] == its start)
- V-03: pass - one time.sleep(0.5) settle plus one enumeration pass total; every stray kill is taskkill /PID <pid> /F under env_seconds("AGENTFLOW_KILL_TIMEOUT", KILL_TIMEOUT) with TimeoutExpired caught via SubprocessError; no new unbounded wait
- V-04: pass - both diff hunks sit inside `if os.name == "nt"` (the worker_start capture at the branch top and the rescan block before `return`); the POSIX tree_pgroups/killpg/20x0.1s-wait path is byte-identical to HEAD^
- V-05: pass - test_kill_tree_rescans_a_descendant_missed_by_the_snapshot reproduces the diagnosed escape deterministically with real processes (mid recorded at the snapshot exits before taskkill via a managed_tree hook; grandchild misses the snapshot, survives taskkill /T as an orphan, is killed by the rescan: assertFalse alive(g)); test_kill_tree_rescan_never_kills_an_unconfirmed_stray covers the never-kill-unconfirmed guard via mocked seams in both directions (stray_start None and 50 < bound 200 not killed + surfaced, 250 killed); fake-devin now answers --version before body (vc/vs guards on %~1 / $1 ahead of the probe and body lines), so tool_version() probes no longer spawn the stray sleeper
New defects (outside the task):
- none observed; the blind spot the developer already declared stands unchanged (a stray under a dead never-recorded intermediate still escapes silently - needs the job backstop, absent on this host)
Cannot verify, needs:
- none
Proposed memory updates:
- known-issues: T-351's bounded rescan verified at 1b66414 (watchdog file 20/0, suite 738/0); its remaining blind spot is a stray under a dead never-recorded intermediate - if the watchdog test flakes again suspect that shape and instrument _job_assign's silent no-op rather than widening the rescan
