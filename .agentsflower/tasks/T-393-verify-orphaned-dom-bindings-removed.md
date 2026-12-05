# T-T-393: Verify orphaned DOM bindings removed (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-262 @ 7770828830c89f67f40df87e1330c889b1fb691d
Independent check: none - independent verifier

## Goal

Independently verify T-262's artifact at the exact SHA
`7770828830c89f67f40df87e1330c889b1fb691d` in a fresh detached
checkout and session. T-262 removed five orphaned
getElementById lookups from `.agentsflower/studio/studio.js`
(activeProjectChip, btnQuickCreate, btnChatNew, btnChatPlus,
btnChatRefresh) plus their if-guarded use sites, and emptied
`RETIRED_LOOKUP_IDS` in test_studio.py so the lookup-resolution
test now fails on ANY new dead binding.

Procedure, fixed: (1) read the diff and Result - the diff must
touch only studio.js and test_studio.py; (2) run
test_studio.py - all tests green; (3) independently enumerate
every literal document.getElementById argument in studio.js and
prove each resolves either to an id in the served index.html or
to markup rendered by JS (the claimed sweep found 134 live
ids - reproduce it independently, do not trust the number);
(4) prove the guard is live: temporarily reintroduce one
removed lookup (e.g. a getElementById for a nonexistent id) in
a scratch copy and show the lookup test flags it;
(5) confirm activateResearchThread and invalidateTreeCache
still have live call sites (handleTaskCreate,
synthesizeTasksFromDiscussion) and no dangling references to
the five removed vars remain anywhere in the repo.
## Acceptance criteria

- [ ] V-01: Independent sweep finds zero unresolved
  getElementById ids (all resolve to index.html or JS-rendered
  markup).
- [ ] V-02: The emptied RETIRED_LOOKUP_IDS guard provably fails
  on a reintroduced dead binding.
- [ ] V-03: No remaining references to the five removed
  vars/ids repo-wide; activateResearchThread still reached by
  live call sites.
- [ ] V-04: test_studio.py fully green; handler-chain tests
  (bound controls reaching real API paths) unchanged and
  passing.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (137 passed / 0 failed; run twice on the exact Verifies SHA, both green)
- `git diff --check` -> pass (exit 0, no output)
Criteria:
- V-01: pass - independent sweep with own script, not the committed test: 141 getElementById( call sites = 139 document.getElementById( + 2 iframe-doc lookups (analyticsFrame.contentDocument, doc); 134 distinct literal document ids, zero unresolved against served index.html (133 ids) plus JS-rendered markup (26 literal ids); the one extra literal, 'hdr', resolves to <header id="hdr"> in .agentsflower/dashboard templates and lives in the iframe document, correctly outside the document.-anchored guard; the five removed ids absent from lookups and html; evidence: .agentsflower/tasks/.runtime/T-393.evidence/T-393.sweep.txt, .agentsflower/tasks/.runtime/T-393.evidence/T-393.callsites.txt
- V-02: pass - scratch copy of .agentsflower in OS temp with injected dead binding const btnGhostT393 = document.getElementById('btnGhostT393Dead') makes test_document_lookup_ids_resolve_to_markup FAIL with {'btnGhostT393Dead'} != frozenset(); scratch removed after run; evidence: .agentsflower/tasks/.runtime/T-393.evidence/T-393.guard_fail.txt
- V-03: pass - repo-wide grep: zero references to the five removed vars/ids in studio.js, index.html, studio.css or any code file; only historical task documents and assertNotIn negative markers in test_studio.py (lines 400-406, 1052-1054); activateResearchThread reached by live call sites at studio.js:1766 (handleTaskCreate) and studio.js:2793 (synthesizeTasksFromDiscussion); evidence: .agentsflower/tasks/.runtime/T-393.evidence/T-393.refs.txt, .agentsflower/tasks/.runtime/T-393.evidence/T-393.callsites.txt
- V-04: pass - 137/137 test_studio.py green on the verbatim check; the diff touches test_studio.py only at the RETIRED_LOOKUP_IDS hunk, so handler-chain tests (test_synthesize_control_handler_posts_real_endpoint POST /api/task/synthesize, taskBoardSearch kanban empty state) are unchanged and pass; diff itself touches only studio.js + test_studio.py; evidence: .agentsflower/tasks/.runtime/T-393.evidence/T-393.check1_test_studio.txt, .agentsflower/tasks/.runtime/T-393.evidence/T-393.callsites.txt
New defects (outside the task):
- invalidateTreeCache (studio.js:1880) is now statically dead: its sole call site sat inside the removed if(btnChatRefresh) handler, and repo-wide grep finds only the definition. It was already unreachable at runtime before this change (btnChatRefresh was always null after T-149), so no behavioral regression - but the task's step-5 expectation of a live call site for it does not hold; cosmetic dead code, candidate for a future cleanup task.
Cannot verify, needs:
- none
Proposed memory updates:
- none
