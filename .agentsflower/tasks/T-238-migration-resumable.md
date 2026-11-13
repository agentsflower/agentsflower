# T-238: Re-run interrupted migration (F03b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-237
Independent check: tester
Branch: t-238-migration-resumable
Worktree: E:/Projects/AgentFlow/worktrees/t-238-migration-resumable
Resume: none

## Goal

An interrupted `.agentflow`->`.agentsflower` migration must be safely
re-runnable. Post-T-237, `install.py` (~line 455-482) handles a partial
`.agentsflower` via the merge loop + `_merge_protected`; this task makes
each interruptible step retry-safe end-to-end.

The injectable steps (enumerate all four in the Result):
1. `legacy_flow.rename(canonical_flow)` - the atomic same-dir rename
   path when no `.agentsflower` exists yet.
2. The per-item merge loop `item.rename(dst)` - a failure mid-loop
   leaves some legacy items moved, some not.
3. `_merge_protected(item, dst, name)` on `state/`/`tasks/` - a failure
   mid-merge can leave a parked canonical loser or a partially merged
   dir; re-run must not lose the parked content or the richer side.
4. `legacy_flow.rmdir()` / the leftover rename - a failure after all
   items moved must still converge (leftover kept or removed cleanly).

Injection mechanism, pinned: monkeypatch `Path.rename` (or
`os.rename`/`Path.rmdir`) in the fixture to raise on the Nth call or
on a matching path - no destructive filesystem tricks. For each step,
run install once with the injected failure, observe the partial state,
then re-run WITHOUT injection and assert convergence: same final tree
as an uninterrupted run, no data loss (populated ledger rows and Task
Files intact, canonical-vs-legacy winners preserved), no empty ledger
where a populated legacy ledger existed.

## Read first

- `.agentsflower/tools/install.py` lines ~440-500 (migration block,
  `_merge_protected`, `_prefer_legacy`, leftover handling)
- `.agentsflower/tests/test_install.py` (T-237 migration fixtures to
  extend)

## Allowed files

- `.agentsflower/tools/install.py`
- `.agentsflower/tests/test_install.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] M-01a: Failure at step 1 (rename) then re-run: converges; no partial state.
- [ ] M-01b: Failure mid merge-loop (step 2, Nth item) then re-run: converges;
  all legacy items reach their correct destination.
- [ ] M-01c: Failure inside `_merge_protected` (step 3) then re-run: converges;
  the richer side and any parked canonical loser are both preserved.
- [ ] M-01d: Failure at rmdir/leftover (step 4) then re-run: converges; leftover
  handling completes, no duplicate leftover dirs.
- [ ] M-02: No path produces an empty ledger where a populated legacy ledger existed.
- [ ] M-03: Clean first-run and already-migrated re-run behavior unchanged.
- [ ] M-04: Regression coverage executes each of M-01a..M-01d via the pinned
  rename/rmdir injection, not only happy paths.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
