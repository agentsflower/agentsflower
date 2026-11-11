# T-188: Finalize preserved graph analytics artifact for 2.18.0

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Backup Tool: devin
Backup Model: gpt-6-astra-high, effort=high
Stage: 8
Depends on: none
Branch: t-188-finalize-preserved-graph-analytics
Worktree: E:\Projects\AgentFlow\worktrees\AgentFlow-t-188-finalize-preserved-graph-analytics
Independent check: tester
Resume: none

## Goal

Finalize the preserved implementation from
`E:\Projects\AgentFlow\worktrees\AgentFlow-t-186-graph-rendering-usage-analytics-release`.
Recover its graph-history fix, model/platform usage analytics, time/cost and
plan/fact views, finish verification, and create one clean commit for 2.18.0.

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

PORT=8913

## Acceptance criteria

- [ ] C-01: Preserved T-186 changes are recovered without losing graph history or analytics behavior.
- [ ] C-02: Focused dashboard/studio regression tests pass, including migrated projects and sparse/N/A telemetry.
- [ ] C-03: Full unittest suite passes.
- [ ] C-04: Release metadata consistently reports 2.18.0.
- [ ] C-05: Worktree is clean and has one commit for independent Tester verification.

## Checks

- `python -m unittest discover -s .agentsflower/tests` - C-03
- `<worker-selected focused regression command>` - C-01, C-02
- `<worker-selected version consistency command>` - C-04
- `git status --short` - C-05

## Result

Outcome: blocked
Change: 6088f7b on t-188-finalize-preserved-graph-analytics
Files:
- .agentsflower/dashboard/build.py - ledger_paths()/tasks_paths() replay ledger and Task File git history across .agentsflower/.agentflow/1.x layouts; malformed log/ledger/date inputs degrade instead of aborting; usage_metrics() aggregates model/platform attempts, seconds, tokens, cost and plan-versus-fact; `usage` key added to the graph payload
- .agentsflower/dashboard/graph_template.html - Model & platform usage tables (models, platforms, plan-vs-fact) with N/A rendering; NaN/empty-safe guards for missing tasks, pings, commits and dates
- .agentsflower/dashboard/README.md - .agentsflower paths, cross-layout history note, `usage` payload documentation
- .agentsflower/tools/studio.py - /api/analytics/costs reports by_model/by_platform aggregates, plan_source/fact_source per task, null (N/A) for unrecorded actuals/deltas/totals, byte-size heuristics exposed as estimated_tokens
- .agentsflower/tools/local_adapter.py - User-Agent bumped to AgentsFlower/2.18.0
- .agentsflower/tests/test_dashboard.py - MigratedHistoryTests, SparseInputTests, UsageMetricsTests, GraphPayloadInvariantTests regression coverage
- .agentsflower/tests/test_studio.py - by_model/by_platform assertions and explicit N/A-fallback expectations for empty/sparse telemetry
- .agentsflower/VERSION, AGENTS.md, README.md, CHANGELOG.md, RELEASE_NOTES.md, GUIDE.md, GUIDE.ru.md - release metadata and docs for 2.18.0
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> fail (635 passed / 2 failed / 4 skipped of 637; both failures in test_layout.py)
- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"` -> pass (45 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (121 passed / 0 failed)
- `grep -l "2\.17\.0" .agentsflower/VERSION AGENTS.md README.md GUIDE.md GUIDE.ru.md .agentsflower/tools/studio.py .agentsflower/tools/local_adapter.py .agentsflower/dashboard/build.py .agentsflower/dashboard/graph_template.html` -> pass (no matches; 2.18.0 present in all six version surfaces)
- `git status --short` -> pass (empty; single commit 6088f7b on the task branch)
Criteria:
- C-01: pass - preserved T-186 diff recovered verbatim onto the identical base ba39650 via git apply (14 files, 825+/-184, all inside Allowed files); graph-history and analytics behavior intact
- C-02: pass - focused suite green including MigratedHistoryTests (pre/post-rename replay, legacy-only ledger, empty repo), SparseInputTests, UsageMetricsTests, GraphPayloadInvariantTests, and studio by_model/by_platform plus N/A-fallback coverage
- C-03: fail - full suite 637 tests: 2 failures in .agentsflower/tests/test_layout.py, a file outside Allowed files
- C-04: pass - 2.18.0 in VERSION, the AGENTS.md version block, the README badge, the studio.py fallback and both local_adapter.py User-Agents; CHANGELOG carries the 2.18.0 entry and RELEASE_NOTES is retitled; remaining 2.17.0 mentions are historical entries only
- C-05: pass - worktree clean, branch holds exactly one task commit 6088f7b for independent Tester verification
Question or reason:
`.agentsflower/tests/test_layout.py` must change but is outside Allowed files. Two of its tests assert the pre-2.16.0 `.agentflow/` behavior this task's fix intentionally replaces: `test_task_history_does_not_double_prefix_new_paths` requires `.agentflow/tasks/` keys NOT to be remapped, while the fix (and the new `test_task_file_dates_cover_legacy_paths`) requires them remapped onto `.agentsflower/tasks/` so migrated history lands on the live file paths; `test_dashboard_reads_ledger_history_before_relocation` pins a positional two-`show` mock that ends at `state/tasks.md`, while the fixed fallback chain legitimately finds the ledger at `.agentflow/state/tasks.md` first. No implementation can satisfy those assertions and C-01 at once. Request: widen Allowed files to include `.agentsflower/tests/test_layout.py` (or issue a successor declaring it) so the two stale assertions can be updated to the cross-layout behavior.
Found, not fixed:
- .agentsflower/tests/test_layout.py stale pre-rename assertions described above - out of scope.
Proposed memory updates:
- known-issues: T-188 hit the documented carrier-defect class again (after T-082->T-084, T-094->T-095, T-144->T-148): the contract omitted .agentsflower/tests/test_layout.py from Allowed files although T-186's cross-layout history change legitimately invalidates two of its assertions; blocked pending scope extension. The preserved artifact is committed as 6088f7b on t-188-finalize-preserved-graph-analytics.
