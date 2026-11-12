# T-262: Orphaned DOM bindings (F13b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-261
Independent check: tester
Branch: t-262-orphaned-dom-bindings
Worktree: E:/Projects/AgentFlow/worktrees/t-262-orphaned-dom-bindings
Resume: none

## Goal

Every handler referenced in `studio/studio.js` must be bound to a real element or removed: unused/orphaned handlers and listeners on non-existent elements are cleaned so the supported control set is exactly the reachable one. Supported actions get smoke coverage.

## Read first

- `.agentsflower/studio/studio.js` (all addEventListener/handler refs)
- `.agentsflower/studio/index.html` (real element set)
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/studio/studio.js`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] O-01: No handler references an element absent from index.html (enumerate the check).
- [ ] O-02: Removed handlers are proven unreferenced elsewhere; kept handlers bind to real elements.
- [ ] O-03: Supported controls still smoke-pass (each bound control reaches its API path).
- [ ] O-04: Regression coverage executes nonzero binding cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
