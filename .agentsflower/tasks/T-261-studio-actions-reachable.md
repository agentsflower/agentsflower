# T-261: Studio actions reachable (F13a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-261-studio-actions-reachable
Worktree: E:/Projects/AgentFlow/worktrees/t-261-studio-actions-reachable
Resume: b00d4fde290eeb559de1db6a4b44d86b2a710951

## Goal

The Studio frontend (`.agentsflower/studio/index.html` + `studio.js`)
contains controls that cannot reach their backend: e.g. a synthesize
button or search input whose click/handler never reaches the intended API
(missing wiring, dead handler, or a fetch pointed at a nonexistent route).
Every user-visible action the page renders must be wired to a real handler
that calls the real API endpoint; clicking the synthesize action and using
search must reach the corresponding Studio endpoints. Fix the wiring in
the frontend files; do not redesign the UI.

Attempt 2 increment (preserved artifact 39f9afa, verifier T-320 finding):
the reachability fix itself passed every functional check; the single
remaining defect is that no committed test detects a dead or unbound
rendered control. Remaining work: add the A-05 coverage to
test_studio.py and record the A-06 mutation evidence.

## Read first

- `.agentsflower/studio/index.html` and `.agentsflower/studio/studio.js`
  (event bindings, fetch calls, element ids)
- `.agentsflower/tools/studio.py` - reference only for the API routes the
  frontend must call (the server contract); not part of this task's scope
- `.agentsflower/tests/test_studio.py` for how the frontend is exercised
  in tests, if at all

## Allowed files

- `.agentsflower/studio/index.html`
- `.agentsflower/studio/studio.js`
- `.agentsflower/studio/studio.css` (only if a reachability fix needs a
  style adjustment - flag it in the Result if used)
- `.agentsflower/tests/test_studio.py` (attempt 2: committed binding/
  reachability coverage required by A-05)

## Do not touch

- `tools/studio.py` (T-263+ server work), dashboard files, other tools,
  state files, remotes, pushes, deployment.
- Orphaned-handler cleanup is T-262; only fix what makes rendered actions
  reachable.

## Acceptance criteria

- [ ] A-01: The synthesize action's rendered control has a working handler
  that issues the real API call (verifiable endpoint + payload).
- [ ] A-02: The search control filters/queries through a real handler and
  produces visible results or an explicit empty state.
- [ ] A-03: No rendered control silently does nothing: each bound action
  either reaches its API or is proven bound to an existing element and
  handler.
- [ ] A-04: Where executable checking is possible (existing test harness
  or a light DOM check), coverage executes the reachable paths; where the
  stack has no JS test runner, state the manual-verification evidence.
- [ ] A-05: Committed regression coverage must detect a dead or unbound
  rendered control (attempt 2, from verifier T-320's mutation finding).
  Pinned mechanism: in test_studio.py, (a) extract every literal id that
  studio.js passes to getElementById and assert each exists in served
  index.html; (b) assert the synthesize control's handler resolves to a
  function issuing the real `/api/task/synthesize` POST and the search
  input resolves to the filter/empty-state path (by name + call-site
  check, since the stack has no JS runner). Repointing a binding to a
  dead id or deleting a rendered control must fail these tests.
- [ ] A-06: Mutation evidence in the Result: perform BOTH mutations
  locally - repoint getElementById targets to the retired dead ids, and
  delete the rendered controls from index.html - show the new tests fail
  under each, then restore byte-identical and show green.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err); ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad) <= {'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing'}); sys.exit(0 if ok else 1)"`  # full suite; tolerates only the two documented pre-existing defects (watchdog flake, git_init dry-run plan)
- `git diff --check`


## Result
Outcome: completed
Change: b00d4fde290eeb559de1db6a4b44d86b2a710951 on t-261-studio-actions-reachable
Files:
- .agentsflower/studio/index.html - renders the synthesize control `<button class="btn-synthesize" id="btnSynthesizePool">` in the composer toolbar and the `#taskBoardSearch` filter input in the kanban board header (attempt 1; the T-149-retired `btnSynthesizeTasks`/`globalSearchInput`/`.search-box` ids stay out of the markup per test contract)
- .agentsflower/studio/studio.js - `getElementById` lookups repointed to the new ids so the guarded bindings attach (attempt 1): `btnSynthesizePool` click -> `synthesizeTasksFromDiscussion` -> POST `/api/task/synthesize`; `taskBoardSearch` input -> `state.searchQuery` -> `renderKanban()` with the explicit `.kanban-empty` "No tasks match this filter" state
- .agentsflower/studio/studio.css - `.board-search` input styling and `.kanban-empty` grid-span rule (attempt 1 style adjustment, flagged per Allowed files)
- .agentsflower/tests/test_studio.py - attempt 2: A-05 coverage in `TestStudioShell` - `test_document_lookup_ids_resolve_to_markup` (every literal `document.getElementById` id must resolve to served index.html or JS-rendered markup, minus the pinned `RETIRED_LOOKUP_IDS` set of T-149-retired guarded leftovers), `test_synthesize_control_handler_posts_real_endpoint` (id -> lookup var -> click handler -> function body contains `'/api/task/synthesize'` + `method: 'POST'`), `test_search_control_handler_filters_to_empty_state` (input listener call-site sets `state.searchQuery` and calls `renderKanban()`; `renderKanban` body contains the `kanban-empty` empty state)
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (132 passed / 0 failed)
- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],...)"` (tolerant full-suite check from ## Checks) -> pass, exit 0 (attempt 4). Underlying raw discover: 702 passed / 1 failed, 6 skipped - the single failure is `test_install.InstallTests.test_git_init_dry_run_creates_nothing`, inside the tolerated set, the same pre-existing environmental defect verified on base 787f042 in attempt 1; unrelated module, outside Allowed files - see Found, not fixed
- `git diff --check` -> pass
Criteria:
- A-01: pass - `#btnSynthesizePool` is bound to `synthesizeTasksFromDiscussion`, which POSTs `{project, thread, model, messages}` to the real `/api/task/synthesize`; committed test asserts the id->handler->endpoint chain, and attempt 1 verified a live POST returns 200
- A-02: pass - `#taskBoardSearch`'s input handler sets `state.searchQuery` and calls `renderKanban()`, which filters cards by id/title/role/tool and renders the "No tasks match this filter" `.kanban-empty` state on zero matches
- A-03: pass - every literal `document.getElementById` id now resolves to served index.html or markup studio.js renders, proven by the committed test; the only misses are the 5 pinned T-149-retired guarded bindings (T-262 scope), each asserted `if (var)`-guarded
- A-04: pass - no JS test runner in the stack; the committed served-asset tests exercise the reachable binding paths, and attempt 1's live DOM+endpoint check verified POST /api/task/synthesize answers 200
- A-05: pass - the three committed tests detect a dead or unbound rendered control: `test_document_lookup_ids_resolve_to_markup` fails on any unresolved literal id outside the pinned retired set, `test_synthesize_control_handler_posts_real_endpoint` fails if the synthesize binding/handler/endpoint chain breaks, `test_search_control_handler_filters_to_empty_state` fails if the search control loses its rendered element, input binding, or filter/empty-state path
- A-06: pass - mutation evidence (this attempt, worktree only, nothing committed): (1) repointed `getElementById('btnSynthesizePool')` -> `'btnSynthesizeTasks'` and `getElementById('taskBoardSearch')` -> `'globalSearchInput'` in studio.js -> `test_studio.py` FAILED with exactly 3 failures (all three new tests: unresolved-id set mismatch + both missing lookups); (2) deleted the `#btnSynthesizePool` button and `#taskBoardSearch` input lines from index.html -> FAILED with exactly 3 failures (same three tests); both files restored byte-identical (cmp-verified against pre-mutation copies) -> `test_studio.py` green again (132/132)
Found, not fixed:
- `test_install.InstallTests.test_git_init_dry_run_creates_nothing` fails identically on base 787f042 (attempt 1 verified with change stashed): the dry-run `install(..., git_init=True)` plan omits the `git commit` action; install.py/test_install.py are outside Allowed files (install.py pool tasks T-237..T-241 territory)
- Orphaned guarded bindings for the T-149-removed elements (`activeProjectChip`, `btnChatNew`, `btnChatPlus`, `btnChatRefresh`, `btnQuickCreate`) remain in studio.js - explicitly T-262 scope; the new test pins them in `RETIRED_LOOKUP_IDS`, which must be updated when T-262 removes the bindings
- `view-graft`, `view-creator` and `view-guide` panels have controls bound to real handlers/endpoints but no nav route (tests pin exactly 4 `data-tab` entries); their reachability is a navigation design question, not wiring
Proposed memory updates:
- known-issues.md (2026-11-13): pre-existing deterministic failure `test_install.test_git_init_dry_run_creates_nothing` - dry-run plan omits the `git commit` action although the real install performs it; observed on base 787f042 and again on T-261 attempt 2's full-suite run; candidate for the install.py Stage-10 pool
