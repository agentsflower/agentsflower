# T-340: Migration retry-safety for _merge_protected + leftover (F03b, decomposed)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-339, T-238
Independent check: tester
Branch: t-340-migration-interrupt-protected
Worktree: E:/Projects/AgentFlow/worktrees/t-340-migration-interrupt-protected
Resume: none

## Goal

Second half of T-238's scope (decomposed because the combined unit
assessed Hard at 1.75). Make the last two interruptible migration
steps retry-safe in `.agentsflower/tools/install.py`:

- Step 3: `_merge_protected(item, dst, name)` on `state/`/`tasks/` - a
  failure mid-merge can leave a parked canonical loser or a partially
  merged dir. Re-run must not lose the parked content or the richer
  side, and `_prefer_legacy` semantics must keep picking the real file.
- Step 4: `legacy_flow.rmdir()` / the leftover rename - a failure after
  all items moved must still converge: either the leftover is kept
  under a unique `*-migrated-leftover*` name or removed cleanly; a
  re-run must not create duplicate leftovers or lose parked content.

Injection mechanism, pinned: monkeypatch `Path.rename`/`Path.rmdir` in
the fixture to raise on a matching call - no destructive filesystem
tricks. Do NOT touch the step-1/2 paths; T-339 owns them.

## Read first

- `.agentsflower/tools/install.py` lines ~440-500 (`_merge_protected`,
  `_prefer_legacy`, leftover handling)
- `.agentsflower/tests/test_install.py` (T-237 migration fixtures)

## Allowed files

- `.agentsflower/tools/install.py`
- `.agentsflower/tests/test_install.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.
- The first-run rename path and the per-item merge loop conditionals
  beyond what steps 3-4 require - T-339 owns them.

## Acceptance criteria

- [ ] M-01c: Failure inside `_merge_protected` (parked-loser window) then
  re-run: converges; the richer side and any parked canonical loser are
  both preserved.
- [ ] M-01d: Failure at `rmdir`/leftover then re-run: converges; leftover
  handling completes; no duplicate leftover dirs on successive runs.
- [ ] M-02: No path produces an empty ledger where a populated legacy
  ledger existed.
- [ ] M-04: Regression coverage executes M-01c and M-01d via the pinned
  rename/rmdir injection, not only happy paths.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
