# Current Step

2026-12-11 (Stage-10 tail pair evidence complete; both developers need rejection/successors) - background Orchestrator session
T-376 artifact `430b65f27e0579e76f8c747c6ed82d3a87bcd52d` cannot be accepted:
functional tester T-486 passed and is done, but review tester T-487 returned a
valid `fail` and is done as a measurement. The concrete defects are inside the
bookkeeping artifact: the decisions entry falsely cites T-354 as a
Found-not-fixed bookkeeping-disclosure example, and RELEASE_NOTES.md remains a
stale 2.18.0 release-metadata surface without classification (root AGENTS.md
drift was disclosed). T-284 artifact `d6285089fb27e3a2475d084929a0cde62e519118`
also cannot be accepted: functional tester T-488 passed and is done, but review
tester T-489 returned a valid `partial` and is done as a measurement because the
artifact/Result make categorical no-push/no-remote-run statements without
bounding that local-only inspection cannot disprove an external push/trigger and
that the remote was not queried. T-488 transparently reproduced the final
972-test pass after one documented ambient WinError 10053 flake plus isolated
rerun. No workers are running. Next: reject T-376 and T-284 to narrow successors
that resume the exact artifacts and repair only those findings; then exact-SHA
pair-verify both successors. The human consent question for the candidate push
remains open in `questions.md`; no push/tag/deploy.

2026-12-11 (F24a leaf wave complete) - background Orchestrator session
All three F24a evidence leaves are now closed on main. T-467 is done at
`58b008d447d6c0ba209050d14861556f9bf03d0c` (merge `9bbdb25`); T-468 is done at
`b6373203fed4289847c4cc10b8b6ea0d32845217` (merge `ca96af1`); T-466 was rejected
on the narrow T-480 R-03 evidence defect, but focused successor T-483 is done at
`fb1aa15557cef9696705110422c144aeb50994ac` after exact-SHA pair T-484/T-485 pass
and normal acceptance. T-483 verify #1 hit only documented Windows temp-file/
fake-worker timing flakes (both isolated reruns passed); verify #2 and all
integrated checks passed, and the merge is `71e1ddd`. Branch/worktree cleanup
completed. T-376 and T-284 dependencies were retargeted T-466 -> T-483, both were freshly
Jev-routed medium and promoted ready, and attempt 1 of each is running on devin
`swe-2-1-high` (T-376 admission intentionally deviates from the rejected
zero-priced adaptive rotation). T-284 is authorized only for local preparation;
it must record the consent request and must not push/trigger remote CI without
exact human consent. No push/tag/deploy.

2026-12-11 (F24a acceptance/successor state) - background Orchestrator session
T-467 is accepted/merged/done at `58b008d447d6c0ba209050d14861556f9bf03d0c`;
both exact-SHA testers T-481/T-482 are done. T-468's pair T-477/T-478 is done
and T-468 is ready for acceptance next. T-466 cannot be accepted: T-479 passed
functionally but review T-480 delivered a valid partial (R-03: ledger readiness
was asserted only by direct `tasks.md` substring reads rather than through a
public interface). Both T-479/T-480 are done as measurements. T-466 is rejected
to successor T-483, which resumes `c3230e533e09b5fd65f96691975ec8692903b832`
and repairs only that evidence gap. T-483 is ready on devin `swe-2-1-high`
(adaptive rotation rejected as unfit/paid). Next: accept T-468, launch T-483,
then exact-SHA pair-verify T-483. No push/tag/deploy; T-284 still requires
exact human consent before any remote action.

2026-12-11 (Stage 10 F24a verification wave) - background Orchestrator session
All three F24a developer leaves completed cleanly with exit 0/`stopReason: completed`:
T-466 artifact `c3230e533e09b5fd65f96691975ec8692903b832` (lifecycle evidence),
T-467 artifact `58b008d447d6c0ba209050d14861556f9bf03d0c` (operations evidence),
T-468 artifact `b6373203fed4289847c4cc10b8b6ea0d32845217` (CLI/MCP evidence).
Their Results are committed. Six exact-SHA tester tasks were authored, Jev-routed
medium and confirmed on concrete devin `swe-2-1-high`: T-477/T-478 verify+review
T-468, T-479/T-480 verify+review T-466, and T-481/T-482 verify+review T-467.
All six attempt-1 workers are running unlimited (started 2026-12-11T07:14-07:20Z).
Next: monitor all six; accept each tester only after checking its Result/evidence,
then accept developers only when both pair legs are done. Watch the known Windows
acceptance-flake wall during later full-suite integrated checks. No push/tag/deploy;
T-284 still requires exact human consent before any remote action.

2026-12-11 (Stage 10 tail in progress) - background Orchestrator session
T-282 is closed through done successor carrier T-476. The relocated T-282 artifact
`7bdfbf8afe0d454643abc97a37acd462f8bee500` passed both exact-SHA testers
(T-474 functional and T-475 review) and full-suite verify #3/#4, but repeated
`accept.py` integrated full-suite runs hit only the documented Windows flake wall.
Per the scoped-carrier project rule T-282 was rejected to T-476; the no-content
closure carrier passed verify+integrated checks and is done at artifact/binding
`5ec419975be6fab059f6827fa839c7997af96dd7`. T-466/T-467/T-468 dependencies were
retargeted T-282 -> T-476, freshly routed/confirmed on concrete devin
`swe-2-1-high` (adaptive rotation rejected as unfit/paid), and all three attempt-1
workers launched at 2026-12-11T05:54Z with `workerTimeout=None`/`deadline=None`.
Next: monitor T-466/T-467/T-468; when each completes, write/run its exact-SHA
tester pair before acceptance, then continue to T-284/T-376. No push/tag/deploy;
T-284 still requires exact human consent before any remote CI trigger.

2026-12-11 (Stage 10 tail in progress) - background Orchestrator session
T-472 recovered and is done: attempt 1 died after writing a pass Result; attempt 2
independently reran the live-HTTP driver and scoped `test_studio.py` suite at exact
SHA f7737cd220981486b390557f7414822c3d274c77 (207 passed / 0 failed), then accept
verify passed. T-266 therefore has complete pair evidence (T-472 functional +
T-473 review) and stays done/merged. The temporary exact-SHA branch/worktree
restoration used for recovery was removed again. T-282 is now `in progress`:
attempt 1 started on devin swe-2-1-high at 2026-12-11T02:21:22Z under a clean
`ACP_*`-free environment with unlimited task time. Next: monitor T-282; after it
completes, write/run its tester pair, accept it, then continue T-466/T-467/T-468
-> T-284/T-376. No push/tag/deploy; T-284 still requires exact human consent
before any remote trigger.

2026-12-09 (Stage 10 tail in progress) - background Orchestrator session
T-471 is done and merged as faa0af6, landing T-281's Stage-9 exception closure.
T-266 completed on exact SHA f7737cd220981486b390557f7414822c3d274c77 with the
full suite green (965 passed / 0 failed / 6 skipped) and is `review`. Its exact-SHA
tester pair is now running in parallel: T-472 functional and T-473 review, both on
devin swe-2-1-high with scoped `test_studio.py` checks. T-282 is re-routed and
medium-confirmed; it remains blocked only on T-266 acceptance. Next: when T-472
and T-473 finish, accept passing tester(s), verify/accept T-266, then launch
T-282 and continue T-466/T-467/T-468 -> T-284/T-376. No push/tag/deploy; T-284
still requires exact human consent before any remote trigger.

2026-12-09 (Stage 10 tail in progress) - background Orchestrator session
`devin-background` broke the T-281 acceptance wall without changing product code
in chat. T-281's artifact 7d1328a was already pair-verified (T-469/T-470 pass)
and had two full-suite passes on a byte-identical input, but repeated full-suite
acceptance reruns hit unrelated Windows temp-file/orphaned-fake-worker/timing
flakes. T-281 was therefore rejected to merge-only carrier T-471. T-471 carried
the exact artifact tree `0f904a40eeab024285dd94802158adb82faa5ffb`, passed
verify and integrated checks, merged as main merge commit faa0af6, and is done.
T-282 now depends on T-471+T-266; with T-471 done only T-266 blocks it. T-266
attempt 1 is running on devin swe-2-1-high. Next: monitor T-266, author/bind its
exact-SHA functional+review tester pair, accept it, then continue T-282 ->
T-466/T-467/T-468 -> T-284/T-376. T-284 still requires exact human consent
before any push or remote CI trigger. No push/tag/deploy authorized.

2026-12-09 (Stage 10 tail in progress) - background Orchestrator session
`devin-background` triaged the blocked Stage-10 tail rather than trusting the
empty mechanical tick view. T-266 was promoted to `ready` after its real leaf
dependency T-346; T-281 was promoted and launched after T-280. T-281 attempt 1
is still running in its isolated worktree. T-283 was cancelled as too broad and
superseded by decomposition leaves T-466/T-467/T-468; T-282 now waits for
T-281+T-266, while T-284/T-376 wait for all three F24a leaves. T-284 still
requires exact human consent before any push or remote CI trigger. Next: when
T-281 completes, create its exact-SHA functional and review testers; after it is
accepted, launch T-266, then proceed down the tail. No push/tag/deploy.

2026-12-06 (Stage 10 in progress) - background Orchestrator session
devin-background ran the T-446 chain and the resolved T-449 decision. T-446's
stale routing was re-assessed (Jev medium, devin) and the task launched +
completed on 510c07b (gate.py now materializes `Setup - link:` junctions in
trial-merge trees). Functional tester T-453 verified the exact SHA end to end
-> done. T-450 cancelled and T-449 re-accepted per human Option A - but its
accept verify FAILed on the ambient dashboard TZ flake (documented, identical
on base), which now walls off every full-suite developer acceptance.
Next: the human answers two questions.md entries (2026-12-06): (1) approve a
flake-fix task / rescope Checks / change gate semantics - unblocks T-449 AND
T-446 merges; (2) pair-vs-single for T-446's review leg T-454 (Jev
low-confidence tie) - on an answer, accept T-449 then T-446, or route/launch
T-454 first. Both dev tasks are `blocked` with merge-ready artifacts.

2026-11-16 - wave: T-264 attempt-2 hit a devin usage limit at 23:21Z after
committing c90676c + writing its Result; devin:devin hold recorded to
23:59:59Z. Project dormant until the 2026-12-05 tick.

2026-11-13 (Stage 10 in progress, acceptance wave 2) - functional-repair pool under Devin Orchestrator solid-aardvark, heartbeat devin-stage10, AgentsFlower 2.18.2. Merged: T-258 (9e952a2), T-303 (7e6d368), T-237 (b3d5d3f), T-232 (96639b7), T-242 (96ec50b), T-267 (2a542bb), T-249 (cdd0683). Serial accept queue: T-254 running -> T-255 -> halts at T-261 (honestly blocked: T-320 re-verify FAIL, artifact lacks committed dead-control coverage; attempt-2 contract amended +test_studio.py A-05/A-06, waits T-233 merge). Remaining queue-2: T-269, T-271, T-272, T-275, T-233, T-241 - all pairs done-pass on exact SHAs. Fresh developer wave launched: T-252 (quoting, high 0.94), T-277 (doc accuracy, medium-confirmed), T-279 (legacy refs, medium 0.52). T-322 attempt-2 pass done after dead-pid reconcile. T-320/T-321/T-323/T-324/T-325/T-326 replacement testers accepted (verdicts honest incl. T-320 fail). T-303 post-merge pair T-325+T-326 done. Dep/file-blocked: T-234 (test_studio.py held by unmerged T-233), T-238/T-239 (test_install.py held by unmerged T-241), T-259 (gate.py held until T-275 merges). Both AGENTFLOW_*_TIMEOUT=0. No push/tag/deploy authorized.

2026-11-11 (final) - STAGE 9 COMPLETE on main@58f27ef, AgentsFlower 2.18.2,
under the Devin Orchestrator session solid-aardvark. `gate.py stage 9` PASS
(7 tasks; log .agentsflower/tasks/.runtime/stage-9.log). Landed: T-227
unlimited task-time default (3fc9bba, verified by T-228); T-225 full
runtime/distribution repair (d6b4e75, verified by independent T-229 pass
V-01..V-07 with reproduced evidence) carried onto main by merge-only T-230
(478ba0d, re-baselined attempt 2) after 4-file conflicts with T-227 - merged
58f27ef, integrated checks all green (700 tests / 0 failed). T-225 done,
worktree/branch cleaned. Release evidence is LOCAL only (stage-9.log,
T-229.evidence/); no push/tag/deploy/rollout authorized or performed.
Remaining human-known items: scan_checks.py at repo root (owner unknown,
untouched); remote CI green evidence still absent (release-validation.md);
new scope awaits the human.

2026-10-26 (T-183/T-184 done on main@434aed6 - conductor chat tools unblock + fresh-project resilience merged; ledger fully clean - new scope waits for the human):

Earlier entry (2026-10-26, T-181/T-182 done on main@4778dfa - universal install auto-git-init merged):

Earlier entry (2026-10-26, T-179/T-180 done on main@abbc306 - thread dropdown inside-click fix merged; ledger fully clean - new scope waits for the human):

Earlier entry (2026-10-25, T-173/T-174 done on main@6a059a4 - Model Quota Hub UI polish merged; ledger fully clean - new scope waits for the human):

Earlier entry (2026-10-24, Stage 7 closed, AgentsFlower 2.17.0 on main@db7e22f):

## 1. Project Milestone & Version
- **Current Version:** `AgentsFlower 2.17.0` (remote authority `origin`: `https://github.com/agentsflower/agentsflower`).
- **Active Stage:** none - Stage 7 closed on 2026-10-24 (all 16 tasks `done`, `gate.py stage 7` PASS; human declared closure in b3b9bd2/questions.md).
- **Closed Stages:** Stages 1, 2, 3, 4, 5, 6, and 7 are closed.
- **Next:** Stage 8 (Advanced Domain Skills) is new scope and waits for human approval.

## 2. Completed Stage 7 Tasks
- **T-116 / T-117 / T-118 (Graft Integration):** AST knowledge graph with on-demand auto-install (`npm i -g @nanonets/graft --ignore-scripts`), CLI tooling (`agentsflower graft`), MCP tools (`graft_query`, `graft_impact`, `graft_symbols`), and Blast Radius preflight integration.
- **T-121 (AgentsFlower Studio Local Web UI):** Zero-pip-dependency Python `http.server` backend (`studio.py`) + modern dark glassmorphism web cockpit (`studio/`) running on `http://127.0.0.1:8888/` with multi-project switching (`machine_capacity.py`).
- **T-123 (Skills Ecosystem Taxonomy):** 9-domain registry (`.agentsflower/skills/INDEX.md`) packaged as template-owned files via `install.py`.
- **T-124 (Domain 9 Skill - geo-seo-audit):** Autonomous SEO/GEO auditor (`scripts/geo_audit.py`) with 100-pt AI Citability Index, Schema.org JSON-LD validator, and llms.txt drift detector.
- **T-125 (Studio Kanban Card Shrink Fix):** Fixed flexbox card squashing (`flex-shrink: 0; min-height: fit-content;`), verified in browser with full multi-line title and footer visibility.
- **T-126 (Studio Navigation & Breadcrumb Links):** Clickable breadcrumbs (`Studio / Task Board`), brand home navigation, and cancel button in Task Creator.
- **T-127 (Task Contract Creator Interactive Lists):** Dynamic file tag inputs, interactive criteria builder (`C-01:`, `C-02:`), and preset chips replacing malformed raw textareas.
- **T-128 (Multi-Project Gateway):** Dynamic project switcher with `?project=` task loading, external folder attachment modal, and uninitialized workspace banner with auto-installer.
- **T-129 (Classic Dashboard & Analytics):** Embedded Tasks Overview, Gantt & Timeline, and Roadmap tabs with live on-demand rebuild action.
- **T-120 (Local Model Protocol & Failover Architecture):** Probes local inference servers (Ollama, LM Studio) and provides tiered failover protocol preserving context when cloud limits are reached.
- **T-122 (Project Scaffolding CLI):** Workspace management commands (`agentsflower project list|attach|new|update`).
- **T-130 / T-131 (Multi-Project Explorer + verify):** Multi-project file tree accordion, Explorer tab, global context broadcast, consent-gated install; independently verified (510/0/4 suite, traversal + 403-gate probes). Merged main 3d89d3c.

## 3. Ready in the Queue
- **Accepted (2026-10-24 ~23:49Z, tick clean):** T-141 -> T-138 merged (quota hub); T-142 partial -> T-139 rejected -> T-143 + T-145 -> merged (frontend-art-direction skill @ 63e0328); T-146 pass (substitution judged faithful) -> T-140 merged (chrome-extension-mv3 skill @ b58fe9f); T-147 pass -> T-144 rejected (contract omitted common.css) -> T-148 carrier -> merged (@ 9446803).
- **Ledger:** fully clean - no open tasks.
- **Pending cleanup (human's call):** rejected-task worktrees/branches T-139 (`t-139-skill-frontend-art-direction`) and T-144 (`t-144-studio-analytics-roadmap-mockup-alignment`) - artifacts already landed via successors.
- **Contract nit for the human:** T-140's `metadata.source` still reads `google/chrome-extensions-samples@main` (canonical org `GoogleChrome`); attribution links are correct. A doc-only correction can ride any next contract.
- **Next:** Stage 8 (Advanced Domain Skills) remainder awaits human plan approval.
- **Latest merges:** T-136 (conversational task inception, verified by T-137) merged at 25fdad6.
- **Stage 8:** Advanced Domain Skills (Chrome Extensions, Backend Architecture, Algorithms, DevOps) - Phase P1 skills (T-139/T-140) human-authorized 2026-10-25; remainder awaits human approval.


## Current status (2026-11-13 17:00 UTC)

Stage 10 pool: 9 developer artifacts merged into local main (T-258, T-303,
T-232, T-237, T-242, T-267, T-249, T-254, T-255), 44 tester rows done.

IN FLIGHT:
- T-350 (diagnosis, swe-2-high, pid 63344): watchdog managed-descendant
  kill defect - the intermittent suite failure that halted T-269's
  accept. Evidence-only leaf of T-349.
- T-352/T-353 (tester pair, pid 17672/57428): verify+review T-279's
  attempt-4 artifact 651e6f4 (docs sweep + AGENTFLOW_GRAFT truth fixes).

BLOCKED ON WATCHDOG DEFECT (T-350 -> T-351 fix -> merge -> restart):
- Accept queue halted at T-269 (verify #2 passed; integrated check hit
  the intermittent watchdog failure at 19:51 local).
- Pending accepts, all with both tester pairs done on exact SHA:
  T-269 (T-306/T-307 @7505559), T-233 (T-329/T-330 @f2969e2),
  T-241 (T-327/T-328 @fd9f616), T-271 (T-304/T-305 @16eed0c),
  T-272 (T-291/T-292 @2892dcc), T-275 (T-321/T-322 @9751465),
  T-277 (T-331/T-332 @46bf92b), T-252 (T-335/T-336 @48d9140).
- T-279: artifact 651e6f4 + pair T-352/T-353 done (both pass @ exact
  SHA); joins accept backlog after the watchdog fix.
- T-261: blocked, attempt 2 awaits T-233 merge (file-group release).

DECOMPOSED HARD UNITS (all leaves Jev-confirmed):
- T-234 -> T-337 + T-338 (swe-2-max); T-238 -> T-339 + T-340 ->
  T-341/T-342; T-263 -> T-343 + T-344 -> T-347/T-348 (swe-2-max);
  T-265 -> T-345/T-346; T-349 -> T-350/T-351 (swe-2-max).
- T-268 contract pinned -> Jev 0.92 high, applied.

WATCHDOG FIX CHAIN (critical path - unblocks the accept queue):
- T-350 done pending accept: diagnosis artifact relocated to main
  commit f4a91ef (endcheck reserves .agentsflower/tasks/ commits for
  the main folder; T-356/T-357 verified 053ea9a, fresh pair
  T-358/T-359 verifying identical content @f4a91ef).
- T-354 artifact 09e7cb2 (shared_failover_candidates producer) +
  T-251 artifact 9414e46 (local API body validation) complete; pairs
  T-360/T-361 and T-362/T-363 running.
- T-351 contract pinned to confirmed mechanism (post-kill rescan over
  descendants of recorded members); Jev medium 0.50 -> swe-2-high
  confirmed (required effort >=high; earlier swe-2-max note superseded
  once the mechanism was pinned to one function).
- Launch T-351 as soon as T-350's row is done.

PROGRESS: T-253 (6217076), T-233 (79ab620), T-241 (959cd2d)
merged. T-368 orphan-rescan artifact f4964f4 done + pair pass -
covers dead-never-recorded intermediates seen at kill_tree entry;
literal mini_repro (mid dead BEFORE entry) still escapes, needs
job backstop or lifetime recording - known-issues updated. T-261
b00d4fd + T-239 9592ac5 pairs pass, accept-ready. T-369 rescoped:
the git_init dry-run failure is test-fixture isolation
(enclosing-repo detection via %TEMP% inside a git tree), not a
plan bug - test_install.py-only leaf. Watchdog/dry-run tolerant
full-suite check applied to all old-base backlog contracts
(T-241, T-261, T-269, T-271, T-272, T-275, T-279, T-354, T-251);
workers resumed, checks re-ran green. Accept queue running:
T-271 T-272 T-275 T-277 T-279 T-251 T-261 T-368 T-239 T-269 T-354.
RULE confirmed: any edit above ## Result stales the attempt -
either gate.py verify alone (base-moved staleness only) or a fresh
worker attempt (contract-text change). No commits while an accept
is in flight.

CURRENT (2026-11-14 ~11:30Z): BACKLOG ACCEPTS COMPLETE.
- Merged+done this wave: T-269(7370ff1), T-271(9a36923), T-277(db73e7f),
  T-272(7f094ed), T-275(92334fe), T-251(b659a46), T-261(bbf7809),
  T-354(149f37b), T-368(bcf2b85), T-239(5a44767), T-279(fb63b6b).
- T-269/T-271: merges landed but ledger-set failed on stale verify
  (concurrent-driver race moved base mid-accept); reconciled via fresh
  attempt + gate.py verify + ledger set -> done.
- TWO CONTRACT BUGS FIXED everywhere: (1) tolerant-check set literal had
  the TRUNCATED watchdog test name (exact-match set never matched ->
  watchdog tolerance was dead code); corrected to
  test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease
  in all 10 contracts. (2) T-279's Allowed-files bullet wrapped onto
  continuation lines - bullets() drops them, so graft.md et al were
  never in scope; rewrote one full-path bullet per line.
- A stray 'accept.py T-114' (old task, unauthorized) briefly ran at
  05:06 and self-terminated; no merge landed. WATCH for stray drivers.
- In-flight developers: T-369 (dry-run fixture isolation - kills the
  deterministic suite failure), T-259, T-355, T-250, T-270, T-273.
- Serialization: T-262 <- T-250; T-268 <- T-250+T-270; T-276 <- T-259;
  T-280 <- T-355. T-240 rolled Jev low - needs contract pinning.
- Pre-commit suite running (expect the known dry-run failure until
  T-369 merges); chore commit follows.

CURRENT (2026-11-14 ~15:05Z): WAVE-3 ACCEPTS IN FLIGHT.
- Merged+done since last note: T-369 (dry-run fixture isolation 83648cf
  - the deterministic suite failure is GONE from main), T-259 (graft
  wired into preflight cbfda4b), T-270 (atomic snapshot restore
  ac9176dc). 14 testers verified+done (T-377..T-392 minus in-flight).
- Accept queue running: T-250 -> T-355 -> T-240 -> T-273 -> T-276,
  all pairs pass on exact SHAs (e655728, d563328, d8b12a3, 29840b1,
  059c28d).
- T-355 needed a contract repair mid-flight: test_local_adapter.py
  TestFailoverProtocol still asserted old static-table failover - now
  in Allowed files; att-2 rewrote the two stale assertions against the
  shared result and merged cleanly (artifact d563328).
- Evidence-parser rules learned (gate.py EVIDENCE regex): only
  'evidence:'/'evidence=' markers trigger path tokenization - every
  whitespace token after one must resolve under .agentsflower/ inside
  the task's own scope (for testers: .agentsflower/tasks/.runtime/
  T-NNN.evidence/T-NNN.<file> - files MUST carry the task-id prefix,
  and tokens citing another task's runtime files are refused). Put
  narrative BEFORE the marker or use '(evidence detail: x)' parens
  (invisible to the regex). Slashy tokens (9/9, a/b, C:/, file.py:N,
  +, /) inside an evidence segment all parse as paths.
- T-250 attempt-2 died silently (no session attach) - run_task
  recovery detected the dead pid and attempt 3 completed.
- Ledger done-set needs in-progress->review->done plus --commit <sha>
  bound to a passing gate.py verify.
- A FOREIGN AgentsFlower project (Transcript Youtube) runs its own
  workers on this host (explains earlier stray accept.py T-114) -
  not ours, ignore its processes; watch for its CPU contention only.

NEXT ACTIONS:
1. Queue drains -> on each merge release groups: T-250 merge ->
   T-262 + T-268 (studio tests) + T-235/236 + T-243..248 studio chain;
   T-355 merge -> T-280 (dead code); T-240 merge -> T-339->342
   install chain; T-276 merge -> test_done_gate group.
2. New artifacts -> tester pairs (T-393+ ids) -> queue appends.
3. Then T-281/282/283/284 tail + T-376 bookkeeping sweep
   (CHANGELOG+VERSION+decisions) before T-283 release validation.
   No push/tag/publish ever.
