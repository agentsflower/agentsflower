# T-342: Migration retry-safety for rmdir/leftover (F03b, decomposed)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-339, T-238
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

- [ ] M-01d: Failure at `rmdir`/leftover then re-run: converges;
  leftover handling completes; no duplicate `*-migrated-leftover*`
  dirs on successive re-runs; parked or unmigrated content is never
  silently deleted.
- [ ] M-04: Regression coverage executes M-01d via the pinned
  rmdir/rename injection, not only happy paths.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
