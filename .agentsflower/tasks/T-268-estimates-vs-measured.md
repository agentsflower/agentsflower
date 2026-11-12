# T-268: Estimates vs measured spend (F16b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-267
Independent check: tester
Branch: t-268-estimates-vs-measured
Worktree: E:/Projects/AgentFlow/worktrees/t-268-estimates-vs-measured
Resume: none

## Goal

Analytics in `studio.py` and `dashboard/build.py` must separate estimated costs from measured spend: estimated values are labelled estimates and missing/unsourced values render as N/A - never displayed as measured fact or silently treated as zero. Build on T-267's provenance fields.

## Read first

- `.agentsflower/tools/studio.py` (analytics/spend computation)
- `.agentsflower/tools/dashboard/build.py` (spend display)
- `.agentsflower/tools/plan_route.py` (provenance fields from T-267)
- `.agentsflower/tests/test_studio.py`, `test_dashboard.py`

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tools/dashboard/build.py`
- `.agentsflower/tests/test_studio.py`
- `.agentsflower/tests/test_dashboard.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] E-01: Estimated and measured spend are distinct fields/labels in analytics output.
- [ ] E-02: Missing/unsourced values render N/A (or equivalent), never shown as 0 or measured.
- [ ] E-03: Models with real sources keep exact current display.
- [ ] E-04: Regression coverage executes nonzero estimate/measure/missing cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
