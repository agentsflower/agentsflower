# T-341: Migration retry-safety for _merge_protected (F03b, decomposed)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-339, T-238
Independent check: tester
Branch: t-341-migration-interrupt-protected
Worktree: E:/Projects/AgentFlow/worktrees/t-341-migration-interrupt-protected
Resume: none

## Goal

Leaf of T-238's scope (decomposed: T-238 Hard 1.75 -> T-339 + T-340;
T-340 still Hard 1.92 -> T-341 + T-342). Make the `_merge_protected`
step in `.agentsflower/tools/install.py` (~line 296-314) retry-safe:

A failure mid-merge can leave a parked canonical loser or a partially
merged `state/`/`tasks/` dir. Re-running after such an interruption
must not lose the parked content or the richer side, and
`_prefer_legacy` semantics must keep picking the real file.

Injection mechanism, pinned: monkeypatch `Path.rename` in the fixture
to raise on a matching call inside `_merge_protected` - no destructive
filesystem tricks. Do NOT touch the first-run rename, the per-item
merge loop (T-339), or the `rmdir`/leftover path (T-342) except as
strictly required.

## Read first

- `.agentsflower/tools/install.py` `_merge_protected` and `_prefer_legacy`
  (~lines 285-315) and the merge-loop call site (~line 462-475)
- `.agentsflower/tests/test_install.py` (T-237 migration fixtures)

## Allowed files

- `.agentsflower/tools/install.py`
- `.agentsflower/tests/test_install.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.
- First-run rename and merge-loop logic (T-339); `rmdir`/leftover
  path (T-342).

## Acceptance criteria

- [ ] M-01c: Failure inside `_merge_protected` (incl. the parked-loser
  window after `dst.rename(parked)` and before `item.rename(dst)`)
  then re-run: converges; the richer side and any parked canonical
  loser are both preserved; no file is silently dropped.
- [ ] M-02: No path produces an empty ledger where a populated legacy
  ledger existed.
- [ ] M-04: Regression coverage executes M-01c via the pinned rename
  injection at at least two distinct mid-merge windows, not only
  happy paths.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
