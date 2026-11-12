# T-269: Complete dashboard snapshot (F17a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-269-dashboard-snapshot-complete
Worktree: E:/Projects/AgentFlow/worktrees/t-269-dashboard-snapshot-complete
Resume: none

## Goal

`.agentsflower/dashboard/snapshot.py` produces a dashboard snapshot that
can omit parts of the live dashboard: the snapshot must cover the index,
the graph view, and the roadmap view, with consistent templates, CSS and
JS - a snapshot that renders the index but drops graph/roadmap assets (or
ships mismatched template/asset versions) is incomplete. Verify what the
snapshot currently captures versus what the live dashboard serves, close
the gap, and make consistency checkable (same template/asset set across
all three views, no dangling references).

## Read first

- `.agentsflower/dashboard/snapshot.py`
- `.agentsflower/dashboard/` (template.html, graph_template.html,
  roadmap_template.html, shared css/js) to enumerate what live views need
- `.agentsflower/tests/test_dashboard.py` for snapshot fixtures

## Allowed files

- `.agentsflower/dashboard/snapshot.py`
- `.agentsflower/tests/test_dashboard.py`

## Do not touch

- `dashboard/build.py` (T-268 spans it), other dashboard assets unless the
  snapshot consistency fix requires it, other tools, state files, remotes,
  pushes, deployment.

## Acceptance criteria

- [ ] D-01: A generated snapshot contains working index, graph and roadmap
  views - every asset each view references is present in the snapshot.
- [ ] D-02: Template/CSS/JS versions are consistent across the three
  captured views (no view rendered against a different asset set).
- [ ] D-03: A snapshot produced when one view's source is missing reports
  that gap explicitly rather than silently shipping a partial snapshot.
- [ ] D-04: Regression coverage executes nonzero cases: full three-view
  snapshot completeness, asset consistency, explicit gap report.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
