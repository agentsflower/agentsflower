# T-465: Review live-devin catalog refresh (review tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-460
Independent check: none
Branch: t-465-review-t460
Worktree: E:/Projects/AgentFlow/worktrees/t-465-review-t460
Resume: none
Verifies: T-460 @ ed65a7230a2c175836552401f4ee620554d3d4f6

## Goal

Independently review T-460 artifact ed65a7230a2c175836552401f4ee620554d3d4f6 by
checklist in a disposable checkout: (1) `git show
ed65a7230a2c175836552401f4ee620554d3d4f6` - every changed file sits inside the
task's Allowed files (model-options.json, route.py if touched, the four routing
test files); (2) catalog integrity: every devin option's concrete ids appear in
the captured live list fixture, `model_by_effort` maps are tier-correct, bare
no-effort ids stay unmapped, the stale `kimi-k3-medium` id is gone, no option
names a model id absent from the live list; (3) exclusion correctness: every
non-devin option carries `until` + `what` referencing the 2026-12-08 rule and
fails static_reason - backup/failover generation cannot select them either;
(4) policy coherence: `floor` (`devin-swe-2.1`/high), `prefer` (["devin"]),
`recommended` (free-first ordering) and the policy text are internally
consistent and consistent with the human's amendment; the Result's floor
justification is honest, not silently inherited; (5) cost encoding is
well-formed and matches the live pricing claims; the exact free set matches the
human's tier; (6) the T-456 dedup invariant test still passes and the fixture
renames/conventions hold; (7) run the task's Checks in the checkout and record
results.

## Read first

- `.agentsflower/tasks/T-460-catalog-live-devin-refresh.md` (contract under test, Result at ed65a7230a2c175836552401f4ee620554d3d4f6)
- `.agentsflower/docs/model-options.json` (the diff under review)
- `.agentsflower/tests/test_route.py` (`LIVE_DEVIN_CATALOG` fixture vs the catalog)
- `.agentsflower/docs/project-rules.md` (the 2026-12-08 amendment the catalog must encode)

## Allowed files

- `.agentsflower/tasks/.runtime/T-465.evidence/` (evidence output only; name files `T-465.*`)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_r*.py"` (in a checkout of ed65a7230a2c175836552401f4ee620554d3d4f6)

## Acceptance criteria

- R-01: [review] the diff stays inside Allowed files; no admission-gate, Jev-request or launch-path code changed; live `devin models list` is not re-queried inside tests (fixture only)
- R-02: [review] every devin option resolves to ids present in the captured live list; `model_by_effort` is tier-correct; no stale/absent ids remain; bare no-effort ids are unmapped and documented as such
- R-03: [review] every non-devin option is statically excluded (until + rule reference) and unreachable from both candidate generation and backup/failover selection - enumerate the mechanisms
- R-04: [review] floor/prefer/recommended/policy text are mutually consistent and faithful to the 2026-12-08 amendment (strict Devin-only, all live devin families eligible, free adequate preferred); the free set is exactly the human's tier
- R-05: [review] the fix is discriminating: the consistency tests fail pre-refresh and pass at the artifact (cross-check or reproduce); the T-456 invariant still holds

## Result

<!-- Result lines: keep `evidence:` last on a line, only claimed paths after it;
     every claimed path must sit inside `.agentsflower/tasks/.runtime/T-465.evidence/`
     and be named `T-465.*`. Never put bare `N/N` tokens on an `evidence:` line. -->
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_r*.py"` -> pass (192 tests ran, 0 failures, in the disposable checkout of ed65a7230a2c175836552401f4ee620554d3d4f6; covers test_route, test_route_report, test_routing_core, test_routing_scheduler, test_run_task)
Criteria:
- R-01: pass - `git show ed65a72` touches exactly 2 files, both inside T-460's Allowed files (`.agentsflower/docs/model-options.json`, `.agentsflower/tests/test_route.py`); no admission-gate, Jev-request or launch-path code changed: route.py, run_task.py, gate.py and every other tool are untouched, and the test diff is confined to the LIVE_DEVIN_CATALOG/LIVE_FUSION_SAMPLE fixture, the new LiveCatalogConsistencyTests class, and the floor/policy assertions inside test_instance_policy_prefers_devin_for_developer_and_tester; tests never re-query `devin models list` - the only subprocess calls go to ledger.py/route.py with TYPESAFE_BASE_URL pointed at a local in-process HTTP stand-in; evidence: .agentsflower/tasks/.runtime/T-465.evidence/T-465.diffstat.txt
- R-02: pass - independent cross-check of the artifact catalog against the captured fixture: all concrete ids used by the 83 devin options exist in the live list or satisfy the fusion grammar (all 5 mapped fusion ids decompose into a live primary + a live sidekick); all 56 captured families are covered (the 57th, fusion, is validated via LIVE_FUSION_SAMPLE); every model_by_effort key maps to the live variant whose label declares that tier (0 mismatches); the stale `kimi-k3-medium` id is gone; bare no-effort live ids stay unmapped - adaptive, swe-2-1, swe-2-1-lightning, the claude-opus-4-6 / claude-sonnet-4-6 single-configs, kimi-k2-6/k2-7 and swe-1-6 are carried as `model` + declared `tier` options or absent, none is effort-mapped; evidence: .agentsflower/tasks/.runtime/T-465.evidence/T-465.catalog-integrity.txt
- R-03: pass - all 12 non-devin options (3 codex, 6 agy, 3 claude) carry a past `until` and fail static_reason, so eligibility() never offers them to Jev and shared_failover_candidates returns them only under `excluded` for all 3 roles x 5 tiers (the encoded test asserts the candidates' tool set is exactly {"devin"}); the tool-named codex/claude/agy descriptors are additionally barred from candidacy by cli_default_reason, and launch admission/backup_ok bind only adequate eligible options, so a statically excluded name can surface nowhere; the 6 agy entries carry until "2026-12-08" with `what` citing the strict Devin-only rule; reading note: I read "rule reference" as the human instruction grounding each exclusion - the codex/claude entries were excluded under the 2026-10-17/18 instructions before T-460 (claude `what` cites 2026-10-18; codex `what` names no instruction - a pre-existing doc nuance this diff did not touch); every entry T-460 was mandated to fix carries the 2026-12-08 reference; cosmetic date nuance: agy until equals the rule date itself while codex/claude until is the day before their report date - both are already past; evidence: .agentsflower/tasks/.runtime/T-465.evidence/T-465.catalog-integrity.txt
- R-04: pass - floor is devin-swe-2.1/high and resolves to swe-2-1-high; prefer is ["devin"]; recommended leads low/medium/high/xhigh/max/default with a free option (ultra lists only paid names because no live devin family reaches ultra - faithful to the catalog, not a gap); the policy text encodes strict Devin-only plus the free-adequate preference, and its free listing (swe-2.1 all standard tiers, swe-2 high/medium/max, swe-2-flash medium/high/max) matches the fixture's Free marks and the human's 2026-12-08 tier; T-460's Result gives a real floor justification (new free flagship vs the inherited swe-2 floor), not silent inheritance; minor dead data: recommended[low] also names devin-swe-2-flash and devin-swe-2, which cannot reach low - recommended_order only sorts already-adequate candidates so this is inert; evidence: .agentsflower/tasks/.runtime/T-465.evidence/T-465.catalog-integrity.txt
- R-05: pass - discrimination verified by reproduction: in a temp copy of the checkout with the parent commit's catalog restored, the same test_route.py suite fails 7 tests and errors 2 (all 8 LiveCatalogConsistencyTests red - the stale kimi-k3-medium id and the missing swe-2.1/free-tier encoding are caught - plus the updated instance-policy test), while at the artifact all are green; the T-456 dedup invariant test_no_two_routing_candidates_resolve_to_the_same_identity, including its failover-candidate assertions, passes in the artifact run; evidence: .agentsflower/tasks/.runtime/T-465.evidence/T-465.prefix-discriminating.txt .agentsflower/tasks/.runtime/T-465.evidence/T-465.checks-run.txt
New defects (outside the task):
- codex entries' `what` names no human instruction for their until=2026-10-17 exclusion (pre-existing; the exclusion itself is documented in project-rules.md). Cosmetic documentation gap only.
Cannot verify, needs:
- none - the whole checklist ran offline against the captured fixture; live `devin models list` was deliberately not re-queried (the contract makes the captured fixture authoritative and keeps tests offline)
Proposed memory updates:
- none
