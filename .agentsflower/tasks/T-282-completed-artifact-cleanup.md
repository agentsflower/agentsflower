# T-282: Completed-artifact cleanup (F23c)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-281
Independent check: tester
Branch: t-282-completed-artifact-cleanup
Worktree: E:/Projects/AgentFlow/worktrees/t-282-completed-artifact-cleanup
Resume: none

## Goal

Reconcile leftover task worktrees, runtime records and stale attempt state: each removal must name an owner, the preserved commit SHA, and the accepted replacement. Active tasks, evidence dirs and unresolved work are never deleted. Produce the inventory in the Result.

## Read first

- `.agentsflower/tasks/.runtime/` inventory
- `git worktree list`, `git branch` inventory
- `.agentsflower/state/tasks.md` ledger

## Allowed files

- `.agentsflower/tasks/.runtime/`
- `.agentsflower/state/tasks.md`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

("- [ ] X-01: Full inventory of worktrees/runtime records with keep/remove decision each.\n- [ ] X-02: Every removal records owner + preserved SHA + accepted replacement in the Result.\n- [ ] X-03: No active task's evidence, worktree, or unresolved record is removed.\n- [ ] X-04: Ledger and pool-status reflect the reconciled state.",)

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
