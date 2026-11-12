# T-261: Studio actions reachable (F13a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-261-studio-actions-reachable
Worktree: E:/Projects/AgentFlow/worktrees/t-261-studio-actions-reachable
Resume: 39f9afab7d952f13f9c65d1aa0598c4f57f3190b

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
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result

Outcome: completed
Change: 39f9afab7d952f13f9c65d1aa0598c4f57f3190b on t-261-studio-actions-reachable
Files:
- .agentsflower/studio/index.html - renders the synthesize control `<button class="btn-synthesize" id="btnSynthesizePool">` in the composer toolbar and the `#taskBoardSearch` filter input in the kanban board header (both under new ids; the T-149-retired `btnSynthesizeTasks`/`globalSearchInput`/`.search-box` ids and class stay out of the markup per test contract)
- .agentsflower/studio/studio.js - `getElementById` lookups repointed to the new ids so the existing guarded bindings attach: `btnSynthesizePool` click -> `synthesizeTasksFromDiscussion` -> POST `/api/task/synthesize`; `taskBoardSearch` input -> `state.searchQuery` -> `renderKanban()`; `renderKanban` now renders the explicit `.kanban-empty` "No tasks match this filter" state on a zero-match search
- .agentsflower/studio/studio.css - `.board-search` input styling and `.kanban-empty` grid-span rule (style adjustment required so the restored control is not an unstyled white box - flagged per Allowed files)
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (129 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> fail (699 passed / 1 failed, 6 skipped): the single failure is `test_install.InstallTests.test_git_init_dry_run_creates_nothing`, verified to fail identically on base commit 787f042 with this change stashed - pre-existing install.py dry-run plan defect in an unrelated module; see Found, not fixed
- `git diff --check` -> pass
Criteria:
- A-01: pass - the rendered `.btn-synthesize` control is bound to `synthesizeTasksFromDiscussion`, which POSTs `{project, thread, model, messages}` to the real `/api/task/synthesize` endpoint; a live POST against a booted StudioHandler returned 200 with a synthesized task pool, and the pool card's "Approve & Register Pool in Ledger" button POSTs `/api/task/pool/register` (both endpoints exist in tools/studio.py)
- A-02: pass - `#taskBoardSearch`'s input handler sets `state.searchQuery` and calls `renderKanban()`, which filters cards by id/title/role/tool and, on zero matches, renders the explicit "No tasks match this filter" empty state spanning the board grid
- A-03: pass - audited every rendered interactive element in index.html: nav pills, modals, drawer, resizers, analytics subtabs/toggles, capacity controls, composer, thread dropdown (incl. its own working `threadSearchInput` filter) and task cards are all bound; graft/creator/guide view controls are bound to real endpoints but their views have no nav tab (the 4-tab layout is test-pinned - flagged below); the remaining `getElementById` misses are either ids injected later by `renderInspector`/drawer/iframe markup or the T-149 leftovers that are T-262's cleanup scope, none a rendered-but-dead control
- A-04: pass - no JS test runner in the stack; a light DOM + endpoint check (temp script booting StudioHandler on an ephemeral port, not committed) verified the served HTML contains both controls, studio.js binds both to handlers containing the real fetch paths, all retired ids stay absent, and POST /api/task/synthesize answers 200; `node --check .agentsflower/studio/studio.js` is clean
Found, not fixed:
- `test_install.InstallTests.test_git_init_dry_run_creates_nothing` fails identically on base 787f042 (change stashed): the dry-run `install(..., git_init=True)` plan lists `git init` + `add:` actions but no `git commit` action; .agentsflower/tools/install.py and .agentsflower/tests/test_install.py are outside Allowed files (install.py pool tasks T-237..T-241 territory)
- Orphaned guarded bindings for the T-149-removed elements (`btnChatNew`, `btnChatPlus`, `btnChatRefresh`, `btnQuickCreate`, `activeProjectChip`) remain in studio.js - explicitly T-262 scope, not cleaned here
- `view-graft`, `view-creator` and `view-guide` panels have controls bound to real handlers/endpoints but no nav route (tests pin exactly 4 `data-tab` entries and forbid graft/creator/guide tabs); their reachability is a navigation design question, not wiring
Proposed memory updates:
- known-issues.md (2026-11-12): pre-existing deterministic failure `test_install.test_git_init_dry_run_creates_nothing` - dry-run plan omits the `git commit` action although the real install performs it; observed on base 787f042 while running T-261's full-suite Check; candidate for the install.py Stage-10 pool
