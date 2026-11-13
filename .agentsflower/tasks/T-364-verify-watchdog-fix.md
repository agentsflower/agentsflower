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
