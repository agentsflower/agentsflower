# T-268: Estimates vs measured spend (F16b)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-267
Independent check: tester
Branch: t-268-estimates-vs-measured
Worktree: E:/Projects/AgentFlow/worktrees/t-268-estimates-vs-measured
Resume: none

## Goal

Analytics must separate estimated costs from measured spend: estimated
values are labelled estimates and missing/unsourced values render as
N/A - never displayed as measured fact or silently treated as zero.
Build on T-267's provenance fields (plan_route.py `source`/`as_of`).

Pinned anchors (post-T-267 baseline):
- `get_analytics_costs` in `.agentsflower/tools/studio.py` (~2044-2270)
  already stamps `plan_source` / `fact_source` ("estimate" / "explicit"
  / "computed" / "none") and sets `estimated_tokens` only when
  `has_telemetry` - verify EVERY emitted number honours those labels.
- `_usage_num` aggregation in `.agentsflower/dashboard/build.py`
  (~1002-1105) - plan vs fact buckets; a missing record must stay
  `costUsd: None`, never `0.0`.
- Render path (~1430-1469): a `None` field renders N/A, never a
  fabricated zero, and plan/fact are not conflated in the same cell.

The defect to find and fix: any surface where an estimate is shown
without its "estimate" provenance label, or where a missing/unsourced
value is rendered/aggregated as 0 or as measured.

## Read first

- `.agentsflower/tools/studio.py` `get_analytics_costs` (~2044-2270)
- `.agentsflower/dashboard/build.py` `_usage_num` (~1002-1105) and
  render (~1430-1469)
- `.agentsflower/tools/plan_route.py` provenance fields (~191-283)
- `.agentsflower/tests/test_studio.py`, `test_dashboard.py`

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/dashboard/build.py`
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
