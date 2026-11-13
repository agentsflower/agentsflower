# T-370: Verify Studio actions reachable (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-261 @ b00d4fde290eeb559de1db6a4b44d86b2a710951
Independent check: none - independent verifier

## Goal

Independently verify T-261's artifact at the exact SHA
`b00d4fde290eeb559de1db6a4b44d86b2a710951` in a fresh detached
checkout and session. T-261 made Studio's synthesize action and
task search reachable: `index.html` renders `#btnSynthesizePool`
and `#taskBoardSearch`; `studio.js` binds them to
`synthesizeTasksFromDiscussion` -> POST `/api/task/synthesize`
and `state.searchQuery` -> `renderKanban()` with a `.kanban-empty`
state; `test_studio.py` gained binding/mutation coverage in
`TestStudioShell`; `studio.css` gained `.board-search`/`.kanban-empty`
rules.

Procedure, fixed: (1) read the diff and Result; (2) run the
committed tests; (3) independently re-do the A-06 mutation
experiment in the checkout: repoint the two `getElementById`
lookups to the retired ids -> the new tests must fail; restore
byte-identical; (4) verify every literal `document.getElementById`
id resolves to served markup minus the pinned RETIRED_LOOKUP_IDS
set; (5) if feasible, live-check POST /api/task/synthesize via the
studio test server.

Known-context note: the suite at this base may show the documented
watchdog flake and/or the deterministic
`test_git_init_dry_run_creates_nothing` defect - report honestly;
only the named known-bads may be tolerated.

## Acceptance criteria

- [ ] V-01: `#btnSynthesizePool` -> handler -> real POST
  `/api/task/synthesize` verified in code and (if feasible) live.
- [ ] V-02: `#taskBoardSearch` -> `state.searchQuery` ->
  `renderKanban()` filter + `.kanban-empty` state verified.
- [ ] V-03: All literal getElementById ids resolve to served or
  JS-rendered markup except exactly the pinned retired set.
- [ ] V-04: Mutation check reproduced independently: dead control
  -> committed tests fail; restore -> green.
- [ ] V-05: test_studio.py and the tolerant full-suite check pass
  at this SHA.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (132 passed / 0 failed) - evidence: .agentsflower/tasks/.runtime/T-370.evidence/T-370.test_studio.txt
- `git diff --check` -> pass (exit 0, no whitespace errors)
Criteria:
- V-01: pass - index.html renders `<button ... id="btnSynthesizePool">`; studio.js line 171 looks it up into `btnSynthesizeTasks`, line 339 binds click -> `synthesizeTasksFromDiscussion` (lines 2815-2850), which issues `fetchJSON('/api/task/synthesize', {method: 'POST', body: {project, thread, model, messages}})`; server route confirmed at studio.py `/api/task/synthesize`. Live check on a real StudioHandler instance: POST returned HTTP 200, ok=true, 2 synthesized tasks with blast_radius - evidence: .agentsflower/tasks/.runtime/T-370.evidence/T-370.live-synthesize.txt
- V-02: pass - index.html renders `<input type="search" class="board-search" id="taskBoardSearch">`; studio.js lines 265-269 bind input -> `state.searchQuery` + `renderKanban()`; renderKanban filters tasks by id/title/role/tool (lines 1113-1120) and appends `.kanban-empty` "No tasks match this filter" on zero matches (lines 1153-1162); `.board-search`/`.kanban-empty` rules present in studio.css
- V-03: pass - independent audit: 139 literal `document.getElementById` ids; ids absent from served index.html and JS-rendered markup are exactly {activeProjectChip, btnChatNew, btnChatPlus, btnChatRefresh, btnQuickCreate} = the pinned RETIRED_LOOKUP_IDS set, each bound behind an `if (var)` guard
- V-04: pass - mutation 1 (repoint the two getElementById lookups to the retired ids): suite FAILED with exactly 3 failures, all three new tests (test_document_lookup_ids_resolve_to_markup, test_search_control_handler_filters_to_empty_state, test_synthesize_control_handler_posts_real_endpoint). Mutation 2 (delete the btnSynthesizePool button and taskBoardSearch input lines from index.html): FAILED, same 3 tests. Both files restored byte-identical (sha256 c9b42cca studio.js / 58f799d4 index.html equal pre-mutation hashes, git status clean) and suite green again 132/132. evidence: .agentsflower/tasks/.runtime/T-370.evidence/T-370.mutation-repoint-tests.txt .agentsflower/tasks/.runtime/T-370.evidence/T-370.mutation-delete-tests.txt .agentsflower/tasks/.runtime/T-370.evidence/T-370.hashes-before.txt .agentsflower/tasks/.runtime/T-370.evidence/T-370.restore-green.txt
- V-05: pass - test_studio.py 132/132 OK at b00d4fd; full suite ran 703 tests in ~549s: 702 passed, 6 skipped, 1 failed = test_install.InstallTests.test_git_init_dry_run_creates_nothing, the documented deterministic pre-existing dry-run plan defect (repair tracked as T-369); the watchdog flake did not occur in this run - evidence: .agentsflower/tasks/.runtime/T-370.evidence/T-370.full-suite.txt
New defects (outside the task):
- none observed
Proposed memory updates:
- none; the single tolerated failure is already recorded in known-issues.md (2026-11-13, T-369)
