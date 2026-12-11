# T-266: Selected-project bounds (F15b)

Role: developer
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-346
Independent check: tester
Branch: t-266-selected-project-bounds
Worktree: E:/Projects/AgentFlow/worktrees/t-266-selected-project-bounds
Resume: none

## Goal

`StudioHandler` must bound GET and POST equally to registered/selected projects: any endpoint currently readable cross-project must refuse foreign-project access with the same strictness as mutations - no reads of foreign project files.

## Read first

- `.agentsflower/tools/studio.py` (`StudioHandler` do_GET/do_POST project scoping)
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] B-01: GET endpoints refuse paths/projects outside the selected set (enumerate each
  checked endpoint).
- [ ] B-02: POST refuses foreign targets equally (parity with GET rules).
- [ ] B-03: Selected-project reads/writes work unchanged.
- [ ] B-04: Regression coverage executes nonzero foreign-access cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: f7737cd220981486b390557f7414822c3d274c77 on t-266-selected-project-bounds
Files:
- .agentsflower/tools/studio.py - resolve status, tasks, dashboard, update, and graft targets through the registered-project boundary before project filesystem access
- .agentsflower/tests/test_studio.py - add live HTTP regression coverage for foreign-project refusal and registered-project read/write parity
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (965 ran / 0 failed / 6 skipped)
- `git diff --check` -> pass
Criteria:
- B-01: pass - foreign-project GET returned 403 without secret-content leakage for /api/status, /api/tasks, /api/analytics/costs, /api/task/context, /api/research/list, /api/research/thread, /api/project/tree, /api/file/read, /api/project/git, /api/capacity/probe, /api/capacity/project-state, and /dashboard/index.html. evidence: .agentsflower/tests/test_studio.py
- B-02: pass - foreign-target POST returned 403 for /api/capacity/default-model, /api/capacity/project-toggle, /api/capacity/provider/add, /api/capacity/provider/remove, /api/dashboard/build, /api/analytics/costs, /api/graft/query, /api/graft/impact, /api/chat, /api/research/create, /api/research/update, /api/task/synthesize, /api/task/pool/register, /api/task/register, /api/task/batch, /api/task/move-stage, /api/task/create, and /api/project/update; /api/project/attach and /api/project/create remain the explicit enrollment/install path. evidence: .agentsflower/tests/test_studio.py
- B-03: pass - an attached project still returned 200 for /api/tasks and /api/file/read with the expected file content, and POST /api/research/create plus authorized /api/project/update succeeded with the installer subprocess mocked. evidence: .agentsflower/tests/test_studio.py
- B-04: pass - TestSelectedProjectBounds executes 12 GET and 18 POST foreign-access cases over live HTTP and passes 3/3 in the full suite. evidence: .agentsflower/tests/test_studio.py
Found, not fixed:
- The pre-fix baseline once failed test_adequate_assessed_selection_is_admitted_and_recorded and test_resume_sha_keeps_drafts_bad_sha_refuses_and_start_fresh_resets in test_run_task.py; both passed in isolation and in the final full run, so no reproducible defect was confirmed. Their process-count logic remains sensitive to ambient orphan python processes.
Proposed memory updates:
- none
