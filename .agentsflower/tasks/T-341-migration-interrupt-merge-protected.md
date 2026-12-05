# T-341: Migration retry-safety for _merge_protected (F03b, decomposed)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-339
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

- [ ] M-01: Failure inside `_merge_protected` (incl. the parked-loser
  window after `dst.rename(parked)` and before `item.rename(dst)`)
  then re-run: converges; the richer side and any parked canonical
  loser are both preserved; no file is silently dropped.
- [ ] M-02: No path produces an empty ledger where a populated legacy
  ledger existed.
- [ ] M-04: Regression coverage executes M-01 via the pinned rename
  injection at at least two distinct mid-merge windows, not only
  happy paths.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: a5797eb on t-341-migration-interrupt-protected
Files:
- .agentsflower/tools/install.py - `_merge_protected` now treats a `*.loser`/`*.loser-N` file in the legacy tree as a canonical loser parked by an unfinished swap: it rejoins its legacy slot (when free) for the leftover instead of being carried into `.agentsflower` as a stray marker file; docstring records the resume rule.
- .agentsflower/tests/test_install.py - two pinned-injection retry tests covering the mid-swap windows.
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (837 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- M-01: pass - test_interrupted_merge_swap_parked_loser_retry (failure after `dst.rename(parked)`, before `item.rename(dst)`: real file and parked stub side by side) and test_interrupted_merge_swap_loser_return_retry (failure on `parked.rename(item)`: winner in place, loser still parked); after a plain re-run each tree equals an uninterrupted run's in a reference repo, and the parked stub lands in `.agentflow-migrated-leftover/state/tasks.md` - nothing dropped.
- M-02: pass - both tests assert `.agentsflower/state/tasks.md` holds the stub + REAL_LEDGER_ROW after the retried run; the populated legacy ledger always wins its canonical slot.
- M-04: pass - both tests drive the failure through the pinned `rename_failing_on` monkeypatch of `Path.rename` at two distinct swap renames inside `_merge_protected`, not happy paths.
Found, not fixed:
- The `.loser`/`.loser-N` name is now a reserved merge marker inside merge-protected legacy dirs: a genuine project file with such a name under `.agentflow/state|tasks/` is preserved via the leftover rather than moved into `.agentsflower` - no drop, different destination.
- Interruption on the leftover rename itself (`legacy_flow.rename(leftover)` after a failed `rmdir`) remains T-342 scope.
Proposed memory updates:
- none
