# T-259: Graft wired into preflight (F12b)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-258
Independent check: tester
Branch: t-259-graft-preflight-wiring
Worktree: E:/Projects/AgentFlow/worktrees/t-259-graft-preflight-wiring
Resume: none

## Goal

`graft_blast_radius` in `gate.py` is dead code placed after `main()` - it is never reachable from any check. Wire it into the intended preflight check so a task's blast radius is actually computed at launch/refusal time, or remove the dead definition if the intended call site no longer exists - whichever the code paths prove correct. If wired, missing-graph failure must degrade safely (no crash).

## Read first

- `.agentsflower/tools/gate.py` (`graft_blast_radius`, `preflight`, `main`)
- `.agentsflower/tests/test_done_gate.py`
- `.agentsflower/tests/test_graft.py`

## Allowed files

- `.agentsflower/tools/gate.py`
- `.agentsflower/tests/test_done_gate.py`
- `.agentsflower/tests/test_graft.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] G-01: `graft_blast_radius` is invoked from a live code path (prove the call chain) OR
  is removed as confirmed dead code with no intended consumer.
- [ ] G-02: If wired: missing/erroring graft degrades to a safe no-op, never crashes preflight.
- [ ] G-03: Preflight behavior for non-overlapping tasks unchanged.
- [ ] G-04: Regression coverage executes nonzero wiring cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
