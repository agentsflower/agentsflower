# T-191: Verify graph compatibility, usage analytics, and 2.18.0 release

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 8
Depends on: T-190
Verifies: T-190 @ 6087507
Independent check: none - tester task

## Goal

Independently verify the exact T-190 artifact: migrated-history graph
compatibility for the three named project shapes, model/platform usage
analytics with honest N/A handling, release metadata 2.18.0, and the full
regression suite.

## Read first

- `.agentsflower/tasks/T-190-fix-layout-regressions-and-accept.md`
- `.agentsflower/dashboard/build.py`
- `.agentsflower/dashboard/graph_template.html`
- `.agentsflower/tests/test_layout.py`
- `.agentsflower/tests/test_dashboard.py`
- `.agentsflower/tests/test_studio.py`
- `.agentsflower/VERSION`

## Allowed files

- `.agentsflower/dashboard/build.py`
- `.agentsflower/dashboard/graph_template.html`
- `.agentsflower/dashboard/README.md`
- `.agentsflower/tests/test_dashboard.py`
- `.agentsflower/tests/test_layout.py`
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

- all source files, Task Files, state, git branches, and worktrees

## Setup

Verify the isolated checkout of commit `6087507` prepared by the launcher.

## Port

PORT=8915

## Acceptance criteria

- [ ] V-01: Full unittest suite passes.
- [ ] V-02: Dashboard and layout focused tests pass, including migration and sparse-input regressions.
- [ ] V-03: Studio analytics tests pass, including model/platform aggregates and N/A telemetry.
- [ ] V-04: Version and release metadata consistently report 2.18.0.
- [ ] V-05: The exact commit is clean and contains no changes outside the declared developer scope.

## Checks

- `python -m unittest discover -s .agentsflower/tests` - V-01
- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"` - V-02
- `python -m unittest discover -s .agentsflower/tests -p "test_layout.py"` - V-02
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` - V-03
- `git status --short` - V-05

## Result

Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (637 passed / 0 failed / 4 skipped, 429s)
- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"` -> pass (45 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_layout.py"` -> pass (6 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (121 passed / 0 failed)
- `git status --short` -> pass (empty output, exit 0)
Criteria:
- V-01: pass - evidence: full suite output "Ran 637 tests in 429.476s / OK (skipped=4)" run on detached HEAD 608750770ec035a9f4200701c819f6323cbec3b4
- V-02: pass - evidence: test_dashboard.py 45/45 and test_layout.py 6/6 green; migrated-history regression covered by TestMigratedHistory (test_dashboard.py:677-749: test_history_replays_both_layouts, test_task_file_dates_cover_legacy_paths, test_empty_and_legacy_only_histories_degrade_deterministically, test_build_tasks_tolerates_missing_ledger_columns) replaying the .agentflow -> .agentsflower rename; the two updated test_layout.py assertions check the ledger fallback resolves `<commit>:.agentflow/state/tasks.md` and that .agentflow/tasks/ plus bare tasks/ paths remap onto .agentsflower/tasks/ without double-prefixing; sparse-input regression covered by empty/legacy-only/missing-ledger-column cases; `python .agentsflower/dashboard/build.py` on this migrated repo built graph.html cleanly ("165 tasks, 7 stages, 145 dependencies, 24 successors, 341 commits") covering the three named project shapes' data path
- V-03: pass - evidence: test_studio.py 121/121 green; model/platform aggregates asserted in test_analytics_costs_aggregates_plan_vs_fact_and_stages via by_model and by_platform blocks (test_studio.py:3252-3263); honest N/A telemetry asserted in test_analytics_costs_empty_telemetry_fallbacks_and_unknown_project - null totals, null actuals, fact_source "none" when nothing is recorded, never fabricated zeros (test_studio.py:3265-3337)
- V-04: pass - evidence: .agentsflower/VERSION = 2.18.0; AGENTS.md:8 "AgentsFlower version: 2.18.0"; CHANGELOG.md entry "## 2.18.0 - 2026-10-29" describes this change; RELEASE_NOTES.md title "Release notes - AgentsFlower 2.18.0"; README.md:5 badge version-2.18.0; studio.py get_version() reads VERSION at runtime; local_adapter.py User-Agent strings "AgentsFlower/2.18.0"
- V-05: pass - evidence: `git rev-parse HEAD` = 608750770ec035a9f4200701c819f6323cbec3b4 (matches Verifies); `git status --short` empty; `git diff ba39650..6087507 --stat` lists 15 files, every one inside T-190 Allowed files (dashboard/build.py, graph_template.html, README.md, tests test_dashboard/test_layout/test_studio, tools/studio.py, tools/local_adapter.py, VERSION, CHANGELOG.md, RELEASE_NOTES.md, README.md, AGENTS.md, GUIDE.md, GUIDE.ru.md); nothing under .agentsflower/state/, .agentsflower/tasks/ or docs/project-plan.md
New defects (outside the task):
- none
Cannot verify, needs:
- nothing; AGENTFLOW_EVIDENCE was unset so evidence is quoted inline from command output
Proposed memory updates:
- none

