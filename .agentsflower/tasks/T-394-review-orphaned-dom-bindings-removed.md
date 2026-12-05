# T-T-394: Review orphaned DOM bindings removed (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-262 @ 7770828830c89f67f40df87e1330c889b1fb691d
Independent check: none - independent reviewer

## Goal

Attempt 2 - narrow re-review. Attempt 1 reviewed the full
diff and passed R-01..R-03; its only defect was R-04 partial:
T-262's Result O-02 falsely claimed invalidateTreeCache has
live call sites. The orchestrator corrected T-262's Result
(O-02 now names only activateResearchThread; a Found-not-fixed
entry discloses invalidateTreeCache as defined-but-uncalled
dead code flagged for the T-280 chain). Re-verify ONLY the
corrected claims in T-262's Result against the code at the
same SHA `7770828830c89f67f40df87e1330c889b1fb691d`, keep the
R-01..R-03 verdicts from attempt 1 (their evidence is
unchanged), and re-issue the overall Verdict. Do not modify
anything.

Read `git show 7770828830c89f67f40df87e1330c889b1fb691d` and
judge:

- Completeness: every removed site is genuinely dead - the five
  lookups have no corresponding element in index.html or
  JS-rendered markup; no live code path still references the
  removed vars; removed guarded blocks do not take live logic
  with them.
- Guard preservation: RETIRED_LOOKUP_IDS emptied to frozenset()
  but the loop still runs, so a future pinned retired id is
  still checked; the updated comment is accurate.
- Syntax: studio.js remains valid JS (node --check level); no
  orphaned braces, broken indentation, or half-removed blocks.
- Compatibility: all surviving bindings still resolve; handler
  wiring for live controls untouched.
- Scope: studio.js + test_studio.py only.
- Honesty: every Result claim matches the diff; the
  activateResearchThread live-call-sites claim is true.
## Acceptance criteria

- [ ] R-01: All five removals are provably dead code; nothing
  live was cut.
- [ ] R-02: Guard loop retained over the emptied set; comment
  accurate.
- [ ] R-03: studio.js syntactically sound; no half-removed
  constructs.
- [ ] R-04: Diff scope is the two allowed files; no Result
  claim contradicts the code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: partial
Checks:
- `git diff --check` -> pass (exit 0 on the detached 7770828 worktree; also clean on the commit range 7770828^..7770828)
Criteria:
- R-01: pass - all five ids (activeProjectChip, btnChatNew, btnChatPlus, btnChatRefresh, btnQuickCreate) have zero refs in any *.js/*.html repo-wide; only assertNotIn pins remain in test_studio.py (lines 400-406, 1052-1054). Removed guarded blocks carried no live logic: updateProjectChrome keeps its creatorTargetProject/workspacePathEl updates; activateResearchThread keeps live call sites (studio.js:1766 inside handleTaskCreate bound to createTaskForm submit at :558; :2793 inside synthesizeTasksFromDiscussion bound to btnSynthesizePool which exists in index.html:244); loadTasks/renderProjectAccordion keep live call sites. evidence: .agentsflower/tasks/.runtime/T-394.evidence/T-394.review-checks.txt
- R-02: pass - RETIRED_LOOKUP_IDS = frozenset() and the guard loop `for dead_id in self.RETIRED_LOOKUP_IDS` (assertIsNotNone on the lookup var plus assertRegex `if (var)`) is retained, so a future pinned retired id is still checked; the replacement comment ("The five T-149-retired guarded hooks were removed by T-262, so the pin is empty") matches the code. evidence: .agentsflower/tests/test_studio.py lines 412-454
- R-03: pass - `node --check .agentsflower/studio/studio.js` exits 0; the diff is clean removals with no orphaned braces or half-removed blocks; git diff --check clean on both worktree and commit range. evidence: .agentsflower/tasks/.runtime/T-394.evidence/T-394.review-checks.txt
- R-04: partial - scope verified: `git show --stat` touches only .agentsflower/studio/studio.js and .agentsflower/tests/test_studio.py (5+/37-). Confirmed claims: 134 unique getElementById literal ids (139 occurrences, 3 ids looked up more than once); test_studio.py runs 137/137 OK on this SHA. False claim found: the Result's O-02 says "invalidateTreeCache stays referenced by live call sites (handleTaskCreate, synthesizeTasksFromDiscussion)" - it has zero call sites repo-wide; the removed btnChatRefresh block was its only caller, and the two named functions call activateResearchThread, not invalidateTreeCache. evidence: .agentsflower/tasks/.runtime/T-394.evidence/T-394.review-checks.txt
New defects (outside the task):
- invalidateTreeCache (studio.js:1880) is now defined-but-never-called: this commit removed its only caller in the btnChatRefresh block. Harmless dead code; worth deleting or wiring to a live refresh path in a follow-up.
Cannot verify, needs:
- the Result's full-suite claim "814 ran / 0 failed" - I re-ran test_studio.py only (137/137 OK in 73s); the full suite was not re-run.
Proposed memory updates:
- none

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (exit 0 on the detached 7770828 worktree; also clean on the commit range 7770828^..7770828)
Criteria:
- R-01: pass - kept from attempt 1; evidence unchanged (all five ids have zero live refs; removed guarded blocks carried no live logic). evidence: .agentsflower/tasks/.runtime/T-394.evidence/T-394.review-checks.txt
- R-02: pass - kept from attempt 1; evidence unchanged (guard loop over emptied RETIRED_LOOKUP_IDS frozenset retained; comment accurate). evidence: .agentsflower/tasks/.runtime/T-394.evidence/T-394.review-checks.txt
- R-03: pass - kept from attempt 1; re-confirmed this attempt: `node --check .agentsflower/studio/studio.js` exits 0. evidence: .agentsflower/tasks/.runtime/T-394.evidence/T-394.attempt2-checks.txt
- R-04: pass - scope unchanged (`git show --stat 7770828`: only .agentsflower/studio/studio.js and .agentsflower/tests/test_studio.py). Corrected O-02 claim verified true: activateResearchThread is called at studio.js:1766 inside handleTaskCreate (bound to createTaskForm submit at :558; element exists index.html:380) and at :2793 inside synthesizeTasksFromDiscussion (bound via btnSynthesizeTasks=getElementById('btnSynthesizePool') click at :324; element exists index.html:244); "every kept binding resolves per O-01" consistent with attempt-1 and T-393 sweeps (134 unique literal ids, zero unresolved). New Found-not-fixed entry verified accurate in every part: invalidateTreeCache has exactly one repo-wide ref - its definition at studio.js:1880; the parent revision shows its only call inside the removed `if (btnChatRefresh)` block; btnChatRefresh has zero refs in any markup/JS so the lookup always resolved null and the call was already unreachable before this change; "flagged independently by T-393 and T-394" is true (T-393 Result line 69, T-394 attempt-1 New defects); the T-280 cleanup-chain task exists. No remaining Result claim contradicts the code; the attempt-1 "cannot verify" item is resolved - the full suite was re-run on this SHA: 814 ran / 0 failed / 6 skipped, OK. evidence: .agentsflower/tasks/.runtime/T-394.evidence/T-394.attempt2-checks.txt
New defects (outside the task):
- none beyond the invalidateTreeCache dead code already disclosed in T-262's Found-not-fixed entry
Cannot verify, needs:
- none
Proposed memory updates:
- none
