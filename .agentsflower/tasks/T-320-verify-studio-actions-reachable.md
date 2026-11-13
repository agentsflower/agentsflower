# T-320: Verify studio actions reachable (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-261 @ 39f9afab7d952f13f9c65d1aa0598c4f57f3190b
Independent check: none - independent verifier

## Goal

Independently verify T-261's artifact at the exact SHA `39f9afab7d952f13f9c65d1aa0598c4f57f3190b` in a fresh
detached checkout and session. T-261 made Studio frontend actions reachable: the synthesize control and search handler must reach their real API endpoints; no rendered control may silently do nothing.

Procedure, fixed: (1) read the changed code and its caller surface at
this SHA; (2) drive the changed behavior with real inputs proving the
fixed semantics; (3) check error/edge paths are unchanged; (4) run the
Checks; (5) mutation check - temporarily break the fix and confirm the
new tests fail, restore, confirm green; (6) pre-fix baseline - drive the
same inputs on the parent commit and show the defect reproduced there;
(7) exercise the real caller chain end-to-end, not only unit seams.

## Acceptance criteria

- [ ] V-01: The synthesize action's rendered control issues the real
  API call with a verifiable endpoint and payload.
- [ ] V-02: The search control filters/queries through a real handler and
  produces visible results or an explicit empty state.
- [ ] V-03: No rendered control silently does nothing - each bound action
  reaches its API or is proven bound to an existing element and handler.
- [ ] V-04: Executable coverage drives the reachable paths where a harness
  exists; otherwise manual-verification evidence is stated.
- [ ] V-90: Mutation check - temporarily break the fix and confirm the
  new tests fail; restore and confirm green.
- [ ] V-91: Pre-fix baseline - the same inputs on the parent commit
  reproduce the original defect; show before/after evidence.
- [ ] V-92: `git diff --check` clean; the known environmental
  test_git_init_dry_run_creates_nothing failure is not a defect of this
  artifact (documented: temp fixtures sit inside the user-profile git
  work tree on this host, fails identically on the unmodified base).
- [ ] V-93: Caller chain - drive the change through its real entry
  point/caller end-to-end and confirm the fixed semantics reach the
  caller's observable output.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `git diff --check`

## Result

Outcome: completed
Verdict: fail
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (129 passed / 0 failed) - evidence: .agentsflower/tasks/.runtime/T-320.evidence/T-320.check1_test_studio.txt
- `git diff --check` -> pass (clean worktree; also clean on the artifact range 787f042..39f9afab7d952f13f9c65d1aa0598c4f57f3190b)
Method: disposable detached checkout at 39f9afa; live StudioHandler booted via T-320.boot_studio.py; real served index.html/studio.js driven through a DOM-stub harness (T-320.dom_harness.js) whose fetch proxy hit the live server - element listeners counted, real events dispatched, real HTTP observed; identical procedure on parent 787f042 from a temp worktree.
Criteria:
- V-01: pass - served markup renders #btnSynthesizePool with 1 click listener; dispatching click issued exactly 1 real POST /api/task/synthesize with body {"project","thread":"research","model":"swe-2-high","messages"} -> HTTP 200 -> .task-pool-card appended to #chatStream (poolCardsInChat=1); evidence: .agentsflower/tasks/.runtime/T-320.evidence/T-320.artifact_harness.json
- V-02: pass - #taskBoardSearch rendered with 1 input listener; input "t-00" filtered the real board 264 -> 9 cards; input "zzz-no-such-task-zzz" -> 0 cards plus one .kanban-empty node reading "No tasks match this filter" in .kanban-grid; clearing restored 264 cards and removed the empty node; evidence: .agentsflower/tasks/.runtime/T-320.evidence/T-320.artifact_harness.json (steps.kanban*, empty*)
- V-03: pass - all 72 interactive elements in served markup bound: direct getElementById handlers, createTaskForm submit delegation (btnSubmitTask -> alert blocking manual creation), [data-add-path]/[data-add-crit] chip delegation, nav-item/btn-subtab delegation; getElementById misses limited to the 5 known T-149 leftovers (guarded bindings, T-262 scope) and 2 ids injected by renderInspector markup; no rendered-but-dead control found; evidence: .agentsflower/tasks/.runtime/T-320.evidence/T-320.artifact_harness.json (audit, getElementByIdMisses)
- V-04: pass - server-side reachable paths carry executable coverage (the suite POSTs /api/task/synthesize directly; 129 green); the stack has no JS DOM runner, so the control-to-handler link rests on manual verification - developer stated it and this attempt reproduced it executably via T-320.dom_harness.js; the residual coverage gap is priced under V-90
- V-90: fail - steps: mutation A repointed getElementById('btnSynthesizePool')->'btnSynthesizeTasks' and ('taskBoardSearch')->'globalSearchInput' in studio.js (the exact pre-fix defect): Check 1 still 129/129 OK (T-320.mutation1_test_studio.txt); mutation B deleted both controls from index.html: Check 1 still 129/129 OK (T-320.mutation2_test_studio.txt). The commit adds no test and no existing test asserts presence or binding of the new controls - tests only forbid the retired ids in HTML and require JS/CSS endpoint markers, so the task's own Checks cannot distinguish fixed from broken. Only the external harness detects the mutation (0 listeners, 0 fetches: T-320.mutation_harness.json). Restored byte-identical after each mutation (final git status clean, HEAD 39f9afa).
- V-91: pass - identical harness run on parent 787f042 (own temp worktree, own server): served HTML contains neither the new nor the retired ids; parent js binds dead ids (misses: globalSearchInput, btnSynthesizeTasks); synthesizeFetchCount=0, searchListenerCount=0 - original defect reproduced; evidence: .agentsflower/tasks/.runtime/T-320.evidence/T-320.baseline_harness.json
- V-92: pass - `git diff --check` clean (worktree and 787f042..39f9afa); test_git_init_dry_run_creates_nothing fails identically on the unmodified base (0.49s single-test run: dry-run plan lacks the 'git commit' action) - pre-existing defect/environmental, unrelated to this artifact
- V-93: pass - real caller chain driven end-to-end: served index.html -> real studio.js -> dispatched DOM events -> real fetch -> live StudioHandler -> real JSON response -> observed DOM update (pool card appended, kanban filtered/empty state); not unit seams; evidence: .agentsflower/tasks/.runtime/T-320.evidence/T-320.artifact_harness.json, .agentsflower/tasks/.runtime/T-320.evidence/T-320.boot_studio.py, .agentsflower/tasks/.runtime/T-320.evidence/T-320.dom_harness.js
New defects (outside the task):
- Suite coverage gap (blocks V-90): test_studio.py pins retired-id absence and JS/CSS markers but never asserts a rendered control is bound/reachable, so the dead-control defect class is invisible to the Checks; remedy is a committed binding/reachability test or DOM check, not product code.
Cannot verify, needs:
- nothing; every criterion was executed.
Proposed memory updates:
- known-issues.md (2026-11-13): test_studio.py is blind to dead-control regressions - T-320 showed repointing bindings or removing the rendered controls keeps all 129 tests green; candidate: binding-presence assertions for rendered Studio controls.
