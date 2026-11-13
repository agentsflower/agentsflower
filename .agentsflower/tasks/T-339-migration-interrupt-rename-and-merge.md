# T-339: Migration retry-safety for rename + merge loop (F03b, decomposed)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-241
Independent check: tester
Branch: t-339-migration-interrupt-merge
Worktree: E:/Projects/AgentFlow/worktrees/t-339-migration-interrupt-merge
Resume: none

## Goal

Half of T-238's scope (decomposed because the combined unit assessed
Hard at 1.75). Make the first two interruptible migration steps
retry-safe in `.agentsflower/tools/install.py` (~line 455-475):

- Step 1: `legacy_flow.rename(canonical_flow)` - the atomic rename path
  taken when no `.agentsflower` exists yet.
- Step 2: the per-item merge loop `item.rename(dst)` - a failure mid-
  loop leaves some legacy items moved and some not.

For each step, install with an injected failure, observe partial state,
then re-run WITHOUT injection and assert convergence: identical final
tree to an uninterrupted run, no data loss, canonical-vs-legacy winners
preserved.

Injection mechanism, pinned: monkeypatch `Path.rename` (or the underlying
`os.rename`) in the fixture to raise on the Nth call or on a matching
path - no destructive filesystem tricks. Do NOT touch the
`_merge_protected`/`rmdir` internals except as needed for steps 1-2;
steps 3-4 belong to T-340.

## Read first

- `.agentsflower/tools/install.py` lines ~440-500 (migration block)
- `.agentsflower/tests/test_install.py` (T-237 migration fixtures)

## Allowed files

- `.agentsflower/tools/install.py`
- `.agentsflower/tests/test_install.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.
- `_merge_protected` body and the `rmdir`/leftover path - T-340 owns them.

## Acceptance criteria

- [ ] M-01a: Failure at step 1 (rename) then re-run: converges; no partial
  state.
- [ ] M-01b: Failure mid merge-loop (step 2, Nth item) then re-run:
  converges; all legacy items reach their correct destination; a
  populated legacy `state/`/`tasks/` is never silently lost.
- [ ] M-02: No path produces an empty ledger where a populated legacy
  ledger existed.
- [ ] M-03: Clean first-run and already-migrated re-run behavior
  unchanged.
- [ ] M-04: Regression coverage executes M-01a and M-01b via the pinned
  rename injection, not only happy paths.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
