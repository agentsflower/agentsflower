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
Outcome: completed
Change: 801c2c34f4358eddb1143d78c35845060295b8a5 on t-268-estimates-vs-measured
Files:
- .agentsflower/tools/studio.py - byte-size log estimates no longer folded into measured out_tokens/actual_tokens; execution_time_seconds is None when no duration is recorded (extractor, per-task, stage, by-model/platform, summary); summary/stage model_calls null when zero telemetry; stage tasks_with_telemetry now actually incremented
- .agentsflower/dashboard/build.py - usage_metrics: executionSeconds and per-model/platform seconds emit None when no attempt recorded a duration (was fabricated 0.0)
- .agentsflower/tests/test_studio.py - T-268 regression: Jev-explicit + log-size estimate stays out of actual_* and lands in estimated_tokens; missing telemetry emits null time/calls while recorded counts stay exact
- .agentsflower/tests/test_dashboard.py - T-268 regression: unrecorded duration is null not zero; partial duration records sum only what was recorded
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (836 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- E-01: pass - byte-size log estimate only ever reaches `estimated_tokens`; measured `actual_*`/`fact` fields carry explicit or computed sources only (studio.py:2027-2033)
- E-02: pass - unrecorded duration/call aggregates emit null at task, stage, by-model/platform, summary and dashboard usage levels; stage tasks_with_telemetry no longer stuck at 0 (studio.py:2388-2392, 2484, 2538-2539; build.py:1092, 1100)
- E-03: pass - recorded values unchanged: existing suite asserts T-501/502/503 costs, 405.0s/6 calls summary, 900.0s dashboard executionSeconds all still pass
- E-04: pass - 4 new tests cover estimate (200 est tokens), measure (jev explicit, recorded durations, model_calls) and missing (null seconds/calls/costs) cases
Found, not fixed:
- .agentsflower/studio/studio.js renders `|| 0` fallbacks (e.g. `summary.model_calls || 0`, `Number(x.planned_cost_usd) || 0`), so null API values still display as 0 in the Studio cost UI - outside Allowed files
Proposed memory updates:
- none
