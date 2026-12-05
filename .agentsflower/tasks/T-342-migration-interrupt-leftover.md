# T-342: Migration retry-safety for rmdir/leftover (F03b, decomposed)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-341
Independent check: tester
Branch: t-342-migration-interrupt-leftover
Worktree: E:/Projects/AgentFlow/worktrees/t-342-migration-interrupt-leftover
Resume: none

## Goal

Leaf of T-238's scope (decomposed: T-238 Hard 1.75 -> T-339 + T-340;
T-340 still Hard 1.92 -> T-341 + T-342). Make the `legacy_flow.rmdir()`
/ leftover rename step in `.agentsflower/tools/install.py` (~line
470-481) retry-safe:

A failure after all items moved must still converge - either the
leftover is kept under a unique `*-migrated-leftover*` name or removed
cleanly. A re-run must not create duplicate leftovers, lose parked
content, or re-merge an already-merged tree destructively.

Injection mechanism, pinned: monkeypatch `Path.rmdir`/`Path.rename` in
the fixture to raise on a matching call - no destructive filesystem
tricks. Do NOT touch steps 1-2 (T-339) or `_merge_protected`
internals (T-341) except as strictly required.

## Read first

- `.agentsflower/tools/install.py` the `rmdir`/leftover block
  (~lines 470-482) and `migrate_mcp_configs`
- `.agentsflower/tests/test_install.py` (T-237 migration fixtures)

## Allowed files

- `.agentsflower/tools/install.py`
- `.agentsflower/tests/test_install.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.
- Rename/merge-loop (T-339) and `_merge_protected` internals (T-341).

## Acceptance criteria

- [ ] M-05: Failure at `rmdir`/leftover then re-run: converges;
  leftover handling completes; no duplicate `*-migrated-leftover*`
  dirs on successive re-runs; parked or unmigrated content is never
  silently deleted.
- [ ] M-04: Regression coverage executes M-05 via the pinned
  rmdir/rename injection, not only happy paths.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: 0413685 on t-342-migration-interrupt-leftover
Files:
- .agentsflower/tools/install.py - a failed `legacy_flow.rmdir()` now re-raises when the merge left `.agentflow` empty: nothing remains to preserve, so the run aborts and a re-run removes the remnant cleanly instead of fabricating an empty `.agentflow-migrated-leftover*`; the non-empty path (unique leftover name + note) is unchanged.
- .agentsflower/tests/test_install.py - `rmdir_failing_on` injection fixture plus three pinned-injection retry tests covering the rmdir/leftover windows.
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (852 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- M-05: pass - test_interrupted_leftover_rmdir_empty_dir_aborts_and_recovers (rmdir failure on a merge-emptied `.agentflow`: run aborts, no fabricated leftover, re-run converges to reference), test_interrupted_leftover_rmdir_nonempty_keeps_leftover (injected rmdir failure on a remnant holding losers takes the same leftover path as a natural non-empty rmdir), test_interrupted_leftover_rename_retry_converges (two successive injected leftover-rename failures keep the remnant; the clean re-run creates exactly `.agentflow-migrated-leftover` and a committed re-run adds no `-1` duplicate; losers are preserved in the leftover, never deleted).
- M-04: pass - the three tests drive failures through the pinned `rmdir_failing_on`/`rename_failing_on` monkeypatches of `Path.rmdir`/`Path.rename` at the rmdir and leftover-rename calls, not happy paths.
Found, not fixed:
- none new; the already-tracked plain non-update install ignoring a docs-less `.agentflow` remnant still stands (known-issues 2026-11-14, Orchestrator decision pending).
Proposed memory updates:
- the 2026-11-14 known-issues entry's "remaining migration-interruption surfaces (steps 3-4) are owned by T-341/T-342" can be marked covered once this lands: the rmdir/leftover rename step now converges under injected failure.
