# T-260: Graft analysis status honesty (F12c)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-259
Independent check: tester
Branch: t-260-graft-analysis-status
Worktree: E:/Projects/AgentFlow/worktrees/t-260-graft-analysis-status
Resume: none

## Goal

Graft consumers must distinguish 'graph unavailable/error' from 'genuinely empty result': a missing or failing graft graph must not be reported as an empty blast radius/analysis. Fallback output must be labelled as such.

## Read first

- `.agentsflower/tools/graft.py` (error/empty return shapes)
- `.agentsflower/tools/studio.py` (graft consumer display)
- `.agentsflower/tests/test_graft.py`, `test_studio.py`

## Allowed files

- `.agentsflower/tools/graft.py`
- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_graft.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] S-01: Missing/erroring graft produces a distinct unavailable/error status, never an
  empty-but-healthy result.
- [ ] S-02: A genuinely empty analysis still reports empty correctly.
- [ ] S-03: Studio fallback display is labelled as fallback/unavailable.
- [ ] S-04: Regression coverage executes nonzero error-vs-empty cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
