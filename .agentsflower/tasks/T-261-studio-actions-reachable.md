# T-261: Studio actions reachable (F13a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-261-studio-actions-reachable
Worktree: E:/Projects/AgentFlow/worktrees/t-261-studio-actions-reachable
Resume: none

## Goal

The Studio frontend (`.agentsflower/studio/index.html` + `studio.js`)
contains controls that cannot reach their backend: e.g. a synthesize
button or search input whose click/handler never reaches the intended API
(missing wiring, dead handler, or a fetch pointed at a nonexistent route).
Every user-visible action the page renders must be wired to a real handler
that calls the real API endpoint; clicking the synthesize action and using
search must reach the corresponding Studio endpoints. Fix the wiring in
the frontend files; do not redesign the UI.

## Read first

- `.agentsflower/studio/index.html` and `.agentsflower/studio/studio.js`
  (event bindings, fetch calls, element ids)
- `.agentsflower/tools/studio.py` - reference only for the API routes the
  frontend must call (the server contract); not part of this task's scope
- `.agentsflower/tests/test_studio.py` for how the frontend is exercised
  in tests, if at all

## Allowed files

- `.agentsflower/studio/index.html`
- `.agentsflower/studio/studio.js`
- `.agentsflower/studio/studio.css` (only if a reachability fix needs a
  style adjustment - flag it in the Result if used)

## Do not touch

- `tools/studio.py` (T-263+ server work), dashboard files, other tools,
  state files, remotes, pushes, deployment.
- Orphaned-handler cleanup is T-262; only fix what makes rendered actions
  reachable.

## Acceptance criteria

- [ ] A-01: The synthesize action's rendered control has a working handler
  that issues the real API call (verifiable endpoint + payload).
- [ ] A-02: The search control filters/queries through a real handler and
  produces visible results or an explicit empty state.
- [ ] A-03: No rendered control silently does nothing: each bound action
  either reaches its API or is proven bound to an existing element and
  handler.
- [ ] A-04: Where executable checking is possible (existing test harness
  or a light DOM check), coverage executes the reachable paths; where the
  stack has no JS test runner, state the manual-verification evidence.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
