# T-371: Review Studio actions reachable (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-261 @ b00d4fde290eeb559de1db6a4b44d86b2a710951
Independent check: none - independent reviewer

## Goal

Review-only verification of T-261's artifact at the exact SHA
`b00d4fde290eeb559de1db6a4b44d86b2a710951` in a fresh detached
checkout and session. Do not modify anything - review the change
for correctness, security and honesty.

Read `git show b00d4fde290eeb559de1db6a4b44d86b2a710951` and judge:

- Binding truth: `#btnSynthesizePool` actually wires to a real
  endpoint POST (not a stub); `#taskBoardSearch` actually filters
  via state.searchQuery with a rendered empty state.
- Test quality: the three new TestStudioShell tests assert real
  behavior (id->lookup->handler->endpoint chain, filter path,
  empty state, unresolved-id sweep minus retired set) - nothing
  vacuous or tautological.
- Retired set: RETIRED_LOOKUP_IDS contains exactly the 5 pinned
  T-149-retired ids, all `if (var)`-guarded in studio.js.
- Scope: diff touches only the four allowed files
  (index.html, studio.js, studio.css, test_studio.py).
- Honesty: every Result claim matches the code, including the
  disclosed `test_git_init_dry_run_creates_nothing` defect and
  the T-262-scope orphans.

## Acceptance criteria

- [ ] R-01: Synthesize binding posts to the real endpoint with a
  real payload; search binding filters through renderKanban.
- [ ] R-02: New tests detect dead/unbound controls (assert the
  chain, not just element existence).
- [ ] R-03: Retired set exact; no new dead bindings introduced.
- [ ] R-04: Diff scope is the four allowed files.
- [ ] R-05: No Result claim contradicts the code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (clean verbatim; also clean scoped to HEAD~..HEAD of b00d4fde)
Criteria:
- R-01: pass - (evidence detail: studio.js:171 `btnSynthesizeTasks = getElementById('btnSynthesizePool')`, guarded click binding at studio.js:339 -> `synthesizeTasksFromDiscussion` (studio.js:2815) POSTs `/api/task/synthesize` with real payload `{project, thread, model, messages}` (studio.js:2830-2838); server route studio.py:4238 calls real `synthesize_tasks_from_chat` (studio.py:938, not a stub); `#taskBoardSearch` input listener (studio.js:265-268) sets `state.searchQuery` and calls `renderKanban()` which filters id/title/role/tool (studio.js:1113-1119) and renders `.kanban-empty` "No tasks match this filter" (studio.js:1153-1162); test run log shows live `POST /api/task/synthesize 200`)
- R-02: pass - (evidence detail: the three new TestStudioShell tests assert id-in-html -> lookup var -> addEventListener -> named-function-body chain (`'/api/task/synthesize'` + `method: 'POST'`), input-listener call-site -> `state.searchQuery` + `renderKanban()` -> body contains `state.searchQuery`/`kanban-empty`/empty-state text, and unresolved-id sweep minus pinned retired set; sensitivity proven by + (baseline 3/3 pass; repoint-lookups mutation -> all 3 fail; delete-controls mutation -> all 3 fail, matching the claimed exactly-3-failures evidence); not vacuous) evidence: .agentsflower/tasks/.runtime/T-371.evidence/T-371.mutation_sim.out.txt
- R-03: pass - (evidence detail: RETIRED_LOOKUP_IDS is exactly {activeProjectChip, btnChatNew, btnChatPlus, btnChatRefresh, btnQuickCreate}; all 5 absent from index.html (grep) and each `if (var)`-guarded in studio.js (lines 245, 337, 338, 340, 1821); sweep equality assertion plus simulated mutation show any new dead binding fails)
- R-04: pass - (evidence detail: `git show --stat b00d4fde` touches only .agentsflower/studio/index.html, studio.js, studio.css, .agentsflower/tests/test_studio.py (124 insertions, 4 deletions) - exactly the allowed files)
- R-05: pass - (evidence detail: every Result claim verified at this SHA: payload fields match code; `Ran 132 tests OK` for test_studio.py; full suite `Ran 703 tests, FAILED (failures=1, skipped=6)` with the sole failure being the disclosed `test_install.InstallTests.test_git_init_dry_run_creates_nothing` (dry-run plan lacks `git commit` action); `data-tab="` count is 4 with graft/creator/guide tabs removed (test_studio.py:339, index.html:35-66); retired-id orphans and unreachable view-* panels disclosed as T-262/navigation scope; evidence in)
New defects (outside the task):
- none found; the single full-suite failure is the already-disclosed pre-existing install.py dry-run defect (install.py/test_install.py outside T-261 scope)
Cannot verify, needs:
- nothing blocking; minor test-strength note (not a defect): the retired-id guard assertion only requires one `if (var)` occurrence per id rather than checking every use is guarded - all uses of the 5 vars are in fact guarded at this SHA
Proposed memory updates:
- none; the disclosed `test_git_init_dry_run_creates_nothing` defect is already proposed for known-issues.md by T-261's Result and is being recorded there
