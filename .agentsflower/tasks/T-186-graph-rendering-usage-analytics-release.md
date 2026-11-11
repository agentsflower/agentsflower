# T-186: Graph compatibility, model usage analytics, and 2.18.0 release

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Backup Tool: devin
Backup Model: gpt-6-astra-high, effort=high
Stage: 8
Depends on: none
Branch: t-186-graph-rendering-usage-analytics-release
Worktree: E:\Projects\AgentFlow\worktrees\AgentFlow-t-186-graph-rendering-usage-analytics-release
Independent check: tester
Resume: none

## Goal

Fix migrated-history graph rendering for Gemini to Word, AntiBrowser, and
Transcript Youtube. Add model/platform usage, aggregate time, dollar cost,
and plan-versus-fact views with explicit N/A/empty states when telemetry is
unavailable. Prepare release metadata for version 2.18.0.

## Read first

- `AGENTS.md`
- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/docs/project-rules.md`
- `.agentsflower/docs/project-plan.md`
- `.agentsflower/state/known-issues.md`
- `.agentsflower/dashboard/build.py`
- `.agentsflower/dashboard/graph_template.html`
- `.agentsflower/dashboard/README.md`
- `.agentsflower/tests/test_dashboard.py`
- `.agentsflower/tests/test_studio.py`
- `.agentsflower/tools/studio.py`
- `.agentsflower/tools/local_adapter.py`
- `CHANGELOG.md`
- `.agentsflower/VERSION`

## Allowed files

- `.agentsflower/dashboard/build.py`
- `.agentsflower/dashboard/graph_template.html`
- `.agentsflower/dashboard/README.md`
- `.agentsflower/tests/test_dashboard.py`
- `.agentsflower/tests/test_studio.py`
- `.agentsflower/tools/studio.py`
- `.agentsflower/tools/local_adapter.py`
- `.agentsflower/VERSION`
- `CHANGELOG.md`
- `RELEASE_NOTES.md`
- `README.md`
- `AGENTS.md`
- `GUIDE.md`
- `GUIDE.ru.md`

## Do not touch

- `.agentsflower/state/`
- `.agentsflower/tasks/`
- `.agentsflower/docs/project-plan.md`
- Production deployment, tags, pushes, or external repositories

## Setup

nothing

## Port

PORT=8911

## Rebuild together

nothing

## Acceptance criteria

- [ ] C-01: Root cause of the blank/broken graph view is fixed for all three migrated-history project shapes.
- [ ] C-02: Regression coverage proves timelines/dependencies render meaningfully without uncaught errors.
- [ ] C-03: Optional, legacy, sparse, and malformed graph inputs degrade deterministically to empty/N/A states.
- [ ] C-04: Analytics show aggregate model and platform usage, total time, dollar cost, and plan-versus-fact when telemetry exists.
- [ ] C-05: Missing telemetry is clearly marked N/A or empty and does not fabricate zero-valued facts.
- [ ] C-06: Release metadata consistently reports version 2.18.0 and documents migration behavior.
- [ ] C-07: Focused checks and the full required unittest suite pass.

## Checks

- `python -m unittest discover -s .agentsflower/tests` - C-07
- `<worker-selected focused dashboard regression command>` - C-01, C-02, C-03, C-04, C-05
- `<worker-selected version consistency command>` - C-06

## Result

