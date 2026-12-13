# Questions for the human

- Roadmap layout selection RESOLVED by the human on 2026-10-18:
  all three mockups A (cards), B (journey), C (matrix) are approved.
  Implement a view selector allowing navigation between all three layouts.
  Do not gate implementation on choosing a single variant. Stage ordering,
  diagnostics placement, task-table depth and extra filters were not explicitly
  selected; retain mockup behavior unless a further decision is needed.
- Optional public README source input: exact AI Home Design SaaS URL and
  YouTube Transcript Extension listing URL. Never invent missing IDs/URLs.
- External release gate: CI run 39026298541 on 50adf65 FAILED - all
  windows-latest and macos-latest test jobs exit 1 at the unittest step;
  ubuntu tests and both package-integration jobs pass. Logs are not readable
  without repository auth (API 403). Needed from the human: open the run in the
  browser and paste the failing test names/step output, or authenticate `gh`,
  so the runner-specific failure can be fixed; a rerun happens on the next
  authorized push anyway. Tag/release publication remains human-only.

No additional plan approval is needed for the completed local task pool.

## 2026-10-18 - T-075 tester launch needs a routing decision (RESOLVED: human approved Option B, Devin swe-2-max; T-075 done 2026-10-18) (RESOLVED)

- Task: T-075 (independent tester for completed T-074 @ 5a6510c).
- Resolution: Human approved Option B on 2026-10-18 - scoped auditable exception
  for Devin swe-2-max (same precedent as T-081).
- What was unblocked: T-075 launch; behind it T-074 acceptance, then the
  T-076 -> T-078 -> T-036 -> T-038 chain and T-066.

## 2026-10-18 - T-092 tester launch needs a routing exception decision (RESOLVED: human chose Option D; codex+claude CLIs excluded) (RESOLVED)

- Task: T-092 (independent tester for T-091 @ 0bf4ac0 - closes the last T-078
  residuals: preferred-CLI independence exemption + full-suite evidence).
- Question: the persisted Jev assessment (req_01a14ea7e1837102b871a4fae80b1749)
  is low confidence (0.34): it demands gpt-6-astra class at xhigh effort
  (complexity 1.96/2). The new admission gate (T-076/T-089, now on main)
  refuses the launch without an explicit auditable human exception - the
  machinery you mandated is working. Which do you approve?
  - A: write Routing exception: <reason> in the T-092 header, launch Devin
    gpt-6-astra-xhigh - adequate Devin option meeting the assessed
    requirement, consistent with your Devin preference.
  - B: write Routing exception: <reason> in the T-092 header, launch Devin
    swe-2-max - the scoped exception you chose for T-075 (precedent T-081).
  - C: Codex gpt-6-astra xhigh (Jev's pick) - but Codex tester writes were
    environment-blocked on this machine, so a fresh attempt may fail again.
  - D: re-scope T-092 to a fast-path re-check (T-085 precedent): the bulk of
    the artifact was already independently verified by T-083/T-086/T-088/
    T-090; a narrower contract lowers the assessed complexity and may pass
    the admission gate without an exception. The Orchestrator rewrites and
    re-assesses; no header needed.
- Resolution: the human chose Option D on 2026-10-18 - re-scope T-092 to a
  fast-path re-check (T-085 precedent), Orchestrator rewrites and re-assesses,
  no Routing exception header needed. The human also clarified that the Codex
  and Claude CLIs currently have no usable resources and do not work; both are
  now statically excluded in docs/model-options.json ("until" fields + policy)
  and must be treated as unavailable in every subsequent assessment until the
  human restores them.
- What waits on it: T-092 rewrite+launch -> T-091 acceptance -> T-036 -> T-038 ->
  T-044 -> T-046 -> T-048 and T-066.

## 2026-10-21 - T-036 and T-066 launches need a routing decision (RESOLVED: human chose Option C + check all available models on low confidence) (RESOLVED)

- Task: T-036 (docs alignment, leads the T-038->T-044->T-046->T-048 chain) and
  T-066 (hidden Windows consoles, queued behind the chain on purpose).
- Situation: T-096 merged the routing stack at 08:32Z, so both are unblocked.
  Fresh Jev assessments now refuse at the admission gate, consistently:
  - T-036: req_01a15d98 + req_01a15d9861 - devin-swe-2 at 0.75-0.81 but effort
    xhigh confidence 0.42-0.45 -> status low-confidence (complexity ~1.86/2).
  - T-066: req_01a15d98d2 - devin-swe-2 at 0.92, effort xhigh confidence 0.42
    -> status low-confidence (complexity 1.98/2).
- Resolution: human chose Option C on 2026-10-21:
  1. Re-scope T-036 into smaller, focused tasks with lower assessed complexity
     (separating core instructions/protocol alignment, shipped features docs,
     and user guides/Russian translation parity).
  2. The available model catalog is defined by what is live in the Devin CLI
     (`devin models list`), including swe-2, claude-opus-5.5, claude-sonnet-5.5,
     gpt-6-astra, gpt-6-sol, gpt-6.1-sol, gemini-4-argon, gemini-3.8-flash,
     deepseek-v4-pro, kimi-k3, and other supported families. In cases of ambiguity,
     uncertainty, or low confidence for a candidate, Jev/routing must evaluate the
     other available models in the Devin CLI catalog to select one with higher
     confidence rather than halting.
- What was unblocked: Orchestrator re-scopes T-036 into smaller subtasks under the
  Devin CLI model catalog policy, assessments rerun for high-confidence launch.

## 2026-10-21 - T-066 unlaunchable after catalog re-assessment (RESOLVED: automatic model/platform rotation mandated; no waiting for quota resets) (RESOLVED)

- Task: T-066 (hide Windows background process consoles), stays queued behind
  the T-097 -> T-098 -> T-099 -> T-038 -> T-044 -> T-046 -> T-048 chain.
- Situation: Jev assesses T-066 with devin-swe-2 at 0.96 confidence, but effort
  confidence is 0.45.
- Human instruction (2026-10-21): Waiting for an external platform limit reset (e.g.
  Antigravity until 22:09Z) is rejected. The project must implement and rely on
  automatic rotation of platforms and models based on live availability and capacity.
  When an option or platform is held or uncertain, the orchestrator/router rotates
  through available catalog models and backups without stalling for hours.
- Resolution: Automatic platform/backup rotation enabled by default in tick.py;
  Option C (waiting for agy reset) discarded. T-066 will proceed via dynamic rotation
  to an adequate available model or re-scoping when reached in the queue.
- What waits on it: only T-066; the documentation chain proceeds regardless.

## 2026-10-24 - Stage 7 cannot close: seven `done` ledger rows lack Task Files (RESOLVED: human chose Option A - skeletal Task Files reconstructed; Stage 7 PASS) (RESOLVED)

- Found by `gate.py stage 7` (read-only check after T-130/T-131 acceptance).
- Resolution: Human chose Option A on 2026-10-24 — skeletal Task Files reconstructed for
  T-121, T-123, T-124, T-126, T-127, T-128, T-129 in `.agentsflower/tasks/` matching merged diffs.
- What was unblocked: `gate.py stage 7` passed cleanly (`Stage 7: PASS (12 tasks)`). Stage 7 closed.



## 2026-12-05 - DECISION NEEDED: functional leg of T-449 blocked on Jev low-confidence; pair-vs-single acceptance (RESOLVED: human chose Option A - single-leg acceptance on the T-452 pass; rejected branches preserved) (RESOLVED)

- Where things stand (as of 15:31Z): T-449 artifact e77ebae (probe-path
  stale-state fix on top of T-264's serialized writes) is gate-verified and
  the review leg is DONE - T-452 delivered Verdict: pass on the exact SHA.
  The functional leg T-450 (live-server race verification) cannot launch:
  `route.py` scored low-confidence 3x (~0.32-0.44) - at max complexity Jev
  splits between catalog options `devin` and `devin-swe-2` (structural tie;
  same wall hit T-448 5x before its cancellation). Under the admission gate
  and your routing policy (project-rules: low-confidence blocks the launch,
  only an explicit auditable human exception may replace it) T-450 stays
  blocked.
- T-449 is kept `blocked` deliberately: the gate would already accept it on
  the single review tester, but the Stage-10 authorization runs
  "independent testing, separate review on the exact SHA" as a pair, and a
  `review` row would let the conductor auto-accept on one leg.
- Options:
  - A: approve single-leg acceptance - I move T-449 back to `review`, the
    mechanical accept merges e77ebae; T-450 cancelled.
  - B: keep the pair - you record the routing exception / launch T-450
    yourself (devin swe-2-max), or land a medium+ Jev assessment; then the
    normal flow resumes.
  - C: fix the catalog (model-options.json) so `devin` and `devin-swe-2` are
    not an ambiguous pair for Jev at the max tier - template change; then I
    re-route T-450.
- Resolution: human chose Option A on 2026-12-06 - approve single-leg
  acceptance. The Orchestrator moves T-449 back to `review` so the mechanical
  accept merges e77ebae on the T-452 pass, and cancels T-450.
- Cleanup decision: keep the rejected branches. t-264-serialized-studio-writes
  (c90676c) and t-451-review-t449's checkout stay as archive; no deletion
  approved. Final inventory belongs to T-282.

## 2026-12-06 - T-446 review leg T-454 blocked on Jev low-confidence; pair-vs-single acceptance (RESOLVED: human chose Option C - structural catalog fix mandated as T-456; T-454 stays blocked until re-route after the T-456 merge) (RESOLVED)

- Where things stand (as of 14:33Z): T-446 artifact 510c07b (integrated check
  now materializes `## Setup: - link:` junctions in trial-merge trees) is
  `review` with Outcome completed and all four criteria self-reported pass.
  The functional leg T-453 launched on devin swe-2-max (Jev medium confirmed,
  req_01a24bc178cf7aedaa1561b47ca486fb). The review leg T-454 cannot launch:
  `route.py` scored low-confidence twice, deterministically (devin 0.49 /
  devin-swe-2 0.47 at the high tier, overall 0.46, req_01a24bc17fc57982a577927b0532cb7e
  and req_01a24bc223867da98ee712e3832af963) - the same devin/devin-swe-2
  structural tie that blocked T-450. Under the admission gate and your routing
  policy (low-confidence blocks; only an explicit auditable human exception
  replaces it) T-454 stays blocked.
- Same shape as the resolved T-449 decision, mirrored: this time the
  FUNCTIONAL leg is running and the REVIEW leg is stuck, so a single-leg
  acceptance would rest on functional evidence without an independent code
  review of the diff.
- Options:
  - A: approve single-leg acceptance - if T-453 delivers Verdict pass on
    510c07b, T-446 accepts on the functional leg; T-454 cancelled.
  - B: keep the pair - you record the routing exception / launch T-454
    yourself (devin swe-2-high) or land a medium+ Jev assessment; normal flow
    resumes, T-446 waits for both legs.
  - C: fix the catalog (model-options.json) so `devin` and `devin-swe-2` are
    not an ambiguous pair for Jev at the high tier - template change; then I
    re-route T-454.
- What waits on it: T-446 acceptance. If T-453 finishes before you answer, I
  hold T-446 `blocked` so no mechanical tick accepts on one leg alone.
- Resolution: human chose Option C on 2026-12-06. The structural catalog fix
  is mandated, authored and approved as T-456 (depends on T-455; Stage 10).
  After the T-456 merge the Orchestrator re-routes T-454 fresh; T-454 stays
  `blocked` until then. T-446 acceptance continues to wait for the pair -
  no single-leg acceptance.

## 2026-12-06 - DECISION NEEDED: ambient dashboard TZ flake blocks every full-suite developer acceptance (RESOLVED: human chose Option A - flake-fix task mandated, authored and approved as T-455) (RESOLVED)

- Where things stand (as of 14:47Z): T-449's acceptance stopped at
  `gate.py verify` #2 - the ONLY failing check is
  `test_dashboard.test_demo_task_fields_match_pre_roadmap_build`
  (`createdAt` `+02:00` vs `+03:00`, same instant), the ambient fixture flake
  documented in known-issues 2026-12-05 and reproduced on the unfixed base by
  T-446's worker (946/1) and T-453's scoped runs. Verify and the integrated
  check see only the nonzero exit - a check failing identically on the base
  still fails the gate - so EVERY developer task whose Checks are the
  unscoped `python -m unittest discover -s .agentsflower/tests` is
  unverifiable on this box while the fixture stays TZ-sensitive. Blocked
  right now: T-449 (e77ebae, review leg done), and next T-446 (510c07b,
  functional leg T-453 done) - both otherwise gate-clean.
- Options:
  - A (recommended): approve a small flake-fix developer task - normalize the
    dashboard demo fixture to instant comparison (the fix T-449's Result
    already proposed). After it merges, re-run `accept.py` on T-449 and
    T-446; no contract changes needed.
  - B: amend T-449's and T-446's `## Checks` to a scoped suite (contract
    change on started tasks; weakens the evidence base - not recommended).
  - C: change the gate semantics so a check failing identically on the
    current base is non-blocking ("pre-existing" already detected in `done`;
    template behavior change, needs your decision).
- What waits on it: T-449 merge (e77ebae + T-452 pass ready), T-446 merge
  (510c07b + T-453 pass ready), and implicitly every later full-suite task.
- Resolution: human chose Option A on 2026-12-06. The flake-fix task is
  mandated, authored and approved as T-455 (normalize the demo fixture to
  instant comparison; Stage 10). After the T-455 merge the Orchestrator
  re-runs `accept.py` on T-449 and T-446; no contract changes.

## 2026-12-08 - DECISION NEEDED: T-461 (functional verify of T-456) hit the same devin/devin-swe-2 tie T-456 fixes (RESOLVED: overtaken by events - T-456 merged on the T-462 leg, the tie gone, T-461 re-routed clean and completed as the functional leg) (RESOLVED)

- Where things stand (as of 21:05Z): T-456's artifact 89c32fd is complete
  (Outcome completed, full suite 947/0 on the branch) and waits only on its
  Independent check. The tester pair was authored (T-461 functional +
  T-462 review). T-462 routed devin-swe-2 at 0.52 (medium, confirmed,
  launched). T-461 hit the structural tie twice - 0.49 then 0.47
  (devin ~0.50 / devin-swe-2 ~0.47 at required high tier) - admission
  refuses. The tie exists on main because T-456's fix is not merged yet,
  and T-456 cannot merge without a tester pass: chicken-and-egg.
- Options:
  - A (recommended): single-leg acceptance for T-456 on T-462's review pass
    - the gate needs one done Tester with Verdict: pass; precedents: T-455
    accepted on T-457's single leg, T-449 on T-452's. If T-462 passes I will
    accept T-456 on that leg and cancel T-461 (its pre-merge verify becomes
    moot once the branch merges; the invariant test itself is in the merged
    suite, so the fix stays guarded post-merge).
  - B: human-exception launch of T-461 on devin swe-2-high anyway (the tie
    is a routing-confidence artifact, not a capability doubt - both tied
    options resolve to the same model, so either admission is equivalent).
  - C: keep T-461 blocked until a post-merge functional verify; T-456's
    acceptance still proceeds on T-462 (option A) - T-461's task file would
    then need re-tasking to a post-merge SHA.
- What waits on it: T-456 merge (89c32fd), then T-460 launch (ready, depends
  on T-456), re-routes of T-454 and T-458 under the fixed catalog, then
  T-446 acceptance on the T-453+T-454 pair.
- Update 2026-12-08 23:05Z (orchestrator, devin-background): events overtook the
  question. T-456 accepted and merged on T-462's review leg (option A). After
  the merge the tie is gone: T-461 re-routed clean (devin-swe-2 0.98, medium,
  confirmed) and now runs as the functional leg, completing the pair. Left
  for the human: whether T-461's post-merge functional verify is still wanted
  or can be cancelled as redundant.

## 2026-12-08 - DECISION NEEDED: T-463 (merge-only carrier for T-446) admission refused on the effort axis, not the option (RESOLVED: overtaken by events - post-T-460 assessment ok, T-463 launched on swe-2-1-high, done and merged) (RESOLVED)

- Where things stand (as of 23:25Z): T-446's artifact 510c07b is pair-verified
  (T-453 functional + T-454 review, both Verdict pass; T-454 accepted 23:19Z)
  but its branch predates the T-455 ambient TZ fix - same stale-branch wall
  as T-449. I authored merge-only carrier T-463 (clean merge-tree pre-check,
  Independent check none - T-453+T-454) and rejected T-446 -> T-463.
  Jev's option pick is decisive both times: devin-swe-2 at 0.98 (the floor
  option itself). But required effort is floored to >= high while Jev scores
  the trivial merge "low" effort (confidence 0.38/0.44) -> overall
  0.38/0.44 low-confidence -> assessment status `low-confidence`, admission
  refuses. The model identity is not in doubt; the band arithmetic is.
- Options:
  - A (recommended): human-exception launch of T-463 on devin swe-2-high -
    both assessments agree on the option; the refusal is band arithmetic on a
    floored axis, not a capability or identity question.
  - B: hold T-463 until T-460's catalog refresh lands (its D-04 re-decides
    floor/prefer for the swe-2.1 era); if the floor moves, re-route. The
    effort mismatch may persist anyway - Jev will still call a merge trivial.
  - C: accept the merge manually in your session (git merge
    t-446-integrated-check-setup-links); T-463 then becomes moot and can be
    cancelled.
- What waits on it: T-446's artifact merge - the last unmerged piece of the
  serialized-writes/integrated-check chain. Everything else in this wave is
  either done (T-456, T-459, T-462, T-454) or running (T-460, T-458, T-461).
- Update 2026-12-09 00:50Z (orchestrator, devin-background): resolved without
  the human. After T-460's live-catalog merge the assessment came back `ok`
  (medium, confirmed): Jev priced devin-swe-2.1 at 0.97. Launched T-463 on
  swe-2-1-high (Jev's priced top pick + the free flagship, per the
  free-preferred rule) rather than the adaptive rotation (Jev scored adaptive
  0.00; deviation recorded at admission). Option A's human-exception was not
  needed.

## 2026-12-11 - DECISION NEEDED: remote CI candidate push consent (T-284)

T-284 completed local preparation only. It did not push, dispatch or trigger remote CI.
The exact consent request recorded verbatim by the task is:

"May I push 71e1dddbd4321b8c98273b4fc6b4ce361d6f0e28 to origin as refs/heads/ci-candidate-71e1ddd so the push trigger runs the CI matrix on that exact commit?"

What waits on it: only the optional remote CI evidence gap. No push/tag/deploy is
authorized without the human's explicit answer to this exact request.

### RESOLUTION (2026-12-11, human, verbatim consent in chat)

The human answered YES to the exact request above: push is authorized for
71e1dddbd4321b8c98273b4fc6b4ce361d6f0e28 to origin as
refs/heads/ci-candidate-71e1ddd only. This consent covers that single push and
the resulting CI-matrix run on that exact commit; it is not a general push
authorization. Section closed.
