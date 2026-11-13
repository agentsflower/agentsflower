# T-280: Confirmed dead code removal (F23a)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-280-dead-code-removal
Worktree: E:/Projects/AgentFlow/worktrees/t-280-dead-code-removal
Resume: none

## Goal

Remove only PROVEN-dead code in `local_adapter.py`, `failover.py` and the Studio UI (unreferenced `check_port`, orphan imports/vars, duplicate probe paths): each removal must be backed by an actual consumer search listed in the Result. Anything with a live consumer stays.

## Read first

- `.agentsflower/tools/local_adapter.py`, `failover.py`
- `.agentsflower/studio/studio.js`
- grep/graft consumer evidence (record in Result)

## Allowed files

- `.agentsflower/tools/local_adapter.py`
- `.agentsflower/tools/failover.py`
- `.agentsflower/studio/studio.js`
- `.agentsflower/tests/test_local_adapter.py`
- `.agentsflower/tests/test_failover.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] D-01: Every removed symbol has a consumer-search proof in the Result (0 live callers).
- [ ] D-02: No symbol with any live consumer is touched.
- [ ] D-03: Probe/failover behavior identical before/after (suite green).
- [ ] D-04: Regression coverage still executes nonzero cases post-removal.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
