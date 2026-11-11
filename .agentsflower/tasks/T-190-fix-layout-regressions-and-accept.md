# T-190: Fix layout regression expectations and finalize 2.18.0

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Backup Tool: devin
Backup Model: gpt-6-astra-high, effort=high
Stage: 8
Depends on: none
Branch: t-190-fix-layout-regressions-and-accept
Worktree: E:\Projects\AgentFlow\worktrees\AgentFlow-t-190-fix-layout-regressions-and-accept
Independent check: tester
Resume: none

## Goal

Continue the accepted implementation in commit `6088f7b` and update the two
stale layout tests whose assertions conflict with the new cross-layout
`.agentflow` to `.agentsflower` history behavior. Preserve the graph analytics
implementation and produce a clean commit that passes the complete suite.

## Read first

- `.agentsflower/tasks/T-188-finalize-preserved-graph-analytics.md`
- `.agentsflower/tests/test_layout.py`
- `.agentsflower/dashboard/build.py`
- `.agentsflower/tests/test_dashboard.py`
- `.agentsflower/tests/test_studio.py`
- `.agentsflower/VERSION`

## Allowed files

- `.agentsflower/tests/test_layout.py`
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

Start from or cherry-pick the existing implementation commit `6088f7b` before
editing. Do not reimplement or revert the graph/analytics changes.

## Port

PORT=8914

## Acceptance criteria

- [ ] C-01: The existing 6088f7b graph and analytics implementation is preserved.
- [ ] C-02: The two stale `test_layout.py` assertions are updated to verify the intended cross-layout history behavior.
- [ ] C-03: The complete unittest suite passes with no failures.
- [ ] C-04: The worktree is clean and contains one successor commit suitable for independent Tester verification.

## Checks

- `python -m unittest discover -s .agentsflower/tests` - C-03
- `python -m unittest discover -s .agentsflower/tests -p "test_layout.py"` - C-02
- `git status --short` - C-04

## Result

Outcome: completed
Change: 6087507 on t-190-fix-layout-regressions-and-accept
Files:
- .agentsflower/tests/test_layout.py - test_dashboard_reads_ledger_history_before_relocation now asserts the fallback chain finds the ledger at .agentflow/state/tasks.md; test_task_history_does_not_double_prefix_new_paths now asserts .agentflow/tasks/ and bare tasks/ paths remap onto .agentsflower/tasks/ and a current-layout path passes through without double-prefixing
- all other commit content is the preserved 6088f7b implementation (dashboard/build.py, graph_template.html, README.md, test_dashboard.py, test_studio.py, tools/studio.py, tools/local_adapter.py, VERSION, CHANGELOG.md, RELEASE_NOTES.md, README.md, AGENTS.md, GUIDE.md, GUIDE.ru.md)
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (637 passed / 0 failed / 4 skipped)
- `python -m unittest discover -s .agentsflower/tests -p "test_layout.py"` -> pass (6 passed / 0 failed)
- `git status --short` -> pass (empty)
Criteria:
- C-01: pass - cherry-picked 6088f7b onto ba39650; `git diff 6088f7b HEAD --stat` shows only .agentsflower/tests/test_layout.py (7+/5-); graph history and analytics implementation preserved verbatim
- C-02: pass - the two stale assertions now verify the intended cross-layout history behavior: ledger fallback resolves pre-relocation history at .agentflow/state/tasks.md, and legacy Task File paths land on .agentsflower/tasks/ keys; focused run 6/6 green
- C-03: pass - full suite 637 tests, 0 failures, 4 skipped
- C-04: pass - single commit 6087507 on t-190-fix-layout-regressions-and-accept above ba39650; git status clean
Found, not fixed:
- none
Proposed memory updates:
- none

