# T-187: Recover T-186 graph analytics artifact and finalize 2.18.0

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Backup Tool: devin
Backup Model: gpt-6-astra-high, effort=high
Stage: 8
Depends on: T-186
Branch: t-187-recover-graph-analytics-release
Worktree: E:\Projects\AgentFlow\worktrees\AgentFlow-t-187-recover-graph-analytics-release
Independent check: tester
Resume: none

## Goal

Recover the preserved T-186 implementation from
`E:\Projects\AgentFlow\worktrees\AgentFlow-t-186-graph-rendering-usage-analytics-release`,
finish any missing verification or cleanup, and create the single commit that
delivers Stage 8 graph compatibility, model/platform usage analytics, and the
2.18.0 release metadata.

## Read first

- `.agentsflower/tasks/T-186-graph-rendering-usage-analytics-release.md`
- `E:\Projects\AgentFlow\worktrees\AgentFlow-t-186-graph-rendering-usage-analytics-release`
- `.agentsflower/docs/project-rules.md`
- `.agentsflower/dashboard/build.py`
- `.agentsflower/dashboard/graph_template.html`
- `.agentsflower/tests/test_dashboard.py`
- `.agentsflower/tests/test_studio.py`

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

PORT=8912

## Rebuild together

nothing

## Acceptance criteria

- [ ] C-01: The preserved T-186 artifact is recovered without losing its graph history fix or analytics changes.
- [ ] C-02: Focused dashboard and studio regression tests pass, including the three migrated project shapes and sparse/N/A telemetry.
- [ ] C-03: The full required unittest suite passes.
- [ ] C-04: Version/release metadata is consistently 2.18.0.
- [ ] C-05: Worktree is clean and contains one commit suitable for independent Tester verification.

## Checks

- `python -m unittest discover -s .agentsflower/tests` - C-03
- `<worker-selected focused regression command>` - C-01, C-02
- `<worker-selected version consistency command>` - C-04
- `git status --short` - C-05

## Result

