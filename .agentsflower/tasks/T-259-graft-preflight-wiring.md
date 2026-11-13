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

`graft_blast_radius` in `gate.py` is dead code placed after `main()` - never reachable. Wire it into `preflight`'s open-task overlap loop (~line 450, where `overlap(a, b)` is already checked per open task `o`), concretely:

- Where the loop evaluates open task `o`, ALSO flag a problem when any of this task's allowed paths appears in `graft_blast_radius(o)` - the blast-radius set graft computes for `o`'s allowed files.
- The helper already returns [] on any exception (missing graft module, graph absent, MCP error) - keep that contract; in every failure mode preflight behaves exactly as today (literal overlap only). Never let the graft call crash or slow-fail preflight.
- Message shape: reuse the existing overlap message, noting the hit came via blast radius, so the refusal is diagnosable.
- If inspection proves `graft_blast_radius` cannot return a useful set for open tasks (e.g., it needs a graph that never exists on this host), remove the dead function instead and say which outcome was taken and why.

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
