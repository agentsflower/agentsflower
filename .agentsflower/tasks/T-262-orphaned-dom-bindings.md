# T-262: Orphaned DOM bindings (F13b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-261
Independent check: tester
Branch: t-262-orphaned-dom-bindings
Worktree: E:/Projects/AgentFlow/worktrees/t-262-orphaned-dom-bindings
Resume: none

## Goal

Remove exactly the five orphaned guarded element bindings T-261 pinned in `RETIRED_LOOKUP_IDS` (`activeProjectChip`, `btnChatNew`, `btnChatPlus`, `btnChatRefresh`, `btnQuickCreate` - elements deleted by T-149 whose `document.getElementById` lookups and `if (var)`-guarded listener bindings remain in `studio/studio.js` but can never fire); keep every reachable binding working. Update the test's `RETIRED_LOOKUP_IDS` set accordingly so it stays an accurate pin of removed-vs-retired ids.

## Read first

- `.agentsflower/studio/studio.js` (all addEventListener/handler refs)
- `.agentsflower/studio/index.html` (real element set)
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/studio/studio.js`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] O-01: No handler references an element absent from index.html (enumerate the check).
- [ ] O-02: Removed handlers are proven unreferenced elsewhere; kept handlers bind to real elements.
- [ ] O-03: Supported controls still smoke-pass (each bound control reaches its API path).
- [ ] O-04: Regression coverage executes nonzero binding cases.

## Checks

- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err); ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad) <= {'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing'}); sys.exit(0 if ok else 1)"`  # full suite; tolerates only the two documented pre-existing defects (watchdog flake, git_init dry-run plan)
- `git diff --check`

## Result
Outcome: completed
Change: 7770828830c89f67f40df87e1330c889b1fb691d on t-262-orphaned-dom-bindings
Files:
- .agentsflower/studio/studio.js - removed the five dead getElementById lookups (activeProjectChip, btnQuickCreate, btnChatNew, btnChatPlus, btnChatRefresh) and their if(var)-guarded use sites: the btnQuickCreate click block, the btnChatNew/btnChatPlus activateResearchThread bindings, the btnChatRefresh reload block, and the activeProjectChip text/title update in updateProjectChrome; trimmed the now-stale "header controls" wording from the chat-cockpit comment
- .agentsflower/tests/test_studio.py - RETIRED_LOOKUP_IDS emptied to frozenset() now that no retired guarded bindings remain, with the comment updated; the guard loop over the set is kept so any future pinned retired id is still checked
Checks:
- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err); ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad) <= {'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing'}); sys.exit(0 if ok else 1)"` -> pass (exit 0; raw suite: 814 ran / 0 failed, 6 skipped - both previously tolerated defects passed on this base)
- `git diff --check` -> pass (exit 0)
Criteria:
- O-01: pass - enumerated all 134 remaining literal document.getElementById ids in studio.js: zero unresolved against served index.html + JS-rendered markup (independent sweep); committed test_document_lookup_ids_resolve_to_markup asserts lookups - html_ids - rendered_ids == RETIRED_LOOKUP_IDS, now empty
- O-02: pass - repo-wide grep shows no remaining references to the five removed vars/ids outside the test pinning lists (assertNotIn markers); activateResearchThread stays referenced by live call sites (handleTaskCreate, synthesizeTasksFromDiscussion); every kept binding resolves per O-01
- O-03: pass - 137/137 test_studio.py and the 814-test suite green, including the handler-chain tests asserting bound controls reach real API paths (btnSynthesizePool -> POST /api/task/synthesize; taskBoardSearch -> renderKanban empty state); node --check passes on the edited studio.js
- O-04: pass - test_document_lookup_ids_resolve_to_markup executes over 134 nonzero binding cases and now fails on any new dead binding (with the pin emptied it failed pre-change on exactly the five orphans, then went green after their removal)
Found, not fixed:
- invalidateTreeCache (studio.js:1880) is now defined-but-uncalled: the removed btnChatRefresh block held its only call site. Already unreachable before this change (btnChatRefresh always resolved null), so no behavioral regression - cosmetic dead code left for the T-280 cleanup chain (flagged independently by T-393 and T-394).
Proposed memory updates:
- none; the two previously tolerated suite defects (watchdog flake, git_init dry-run) did not reproduce in this run - 814 ran / 0 failed
