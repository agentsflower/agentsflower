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

An interrupted `.agentflow`->`.agentsflower` migration must be safely re-runnable: retrying after an injected failure at each step preserves conflicting data (never silently overwrites or drops a populated ledger) and converges to the same final state as an uninterrupted run - no empty ledger, no half-copied state.

## Read first

- `.agentsflower/tools/install.py` (migration/conflict-merge path)
- `.agentsflower/tests/test_install.py` (T-237 migration fixtures)

## Allowed files

- `.agentsflower/tools/install.py`
- `.agentsflower/tests/test_install.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] M-01: Failure injected at each migration step, then re-run: converges to a correct
  migrated state; conflicting richer data preserved.
- [ ] M-02: No path produces an empty ledger where a populated legacy ledger existed.
- [ ] M-03: Clean first-run and already-migrated re-run behavior unchanged.
- [ ] M-04: Regression coverage executes nonzero interrupted/retry cases per injectable step.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
