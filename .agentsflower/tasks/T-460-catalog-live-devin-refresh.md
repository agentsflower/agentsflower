# T-460: Refresh the routing catalog to the live Devin model list; complete the non-devin CLI exclusion

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-456
Independent check: tester
Branch: t-460-catalog-live-devin-refresh
Worktree: E:/Projects/AgentFlow/worktrees/t-460-catalog-live-devin-refresh
Resume: ed65a7230a2c175836552401f4ee620554d3d4f6

## Goal

`model-options.json` is stale against the live Devin CLI catalog (`devin models list`, 57 families as of 2026-12-08): it predates the swe-2.1 and swe-2-flash families, effort-id mappings have drifted (`swe-2-1-high` style vs `swe-2-high` style), it carries no free/paid cost signal, and six agy (Antigravity) entries remain routing-eligible even though the human's 2026-12-08 rule makes Devin-only strict - no gemini/claude/codex CLI and no agy at all. Refresh the catalog from the live CLI output so every available devin family stays eligible for Jev scoring with correct concrete effort ids, encode the free/paid distinction so routing prefers free adequate options (free tier per the human on 2026-12-08: swe-2.1 high/max and swe-2-flash high/max; the live list also shows swe-2 high/medium/max free and paid lightning/fast variants), and exclude the remaining non-devin CLI entries with the same `until` mechanism already used for codex/claude. The live `devin models list` is authoritative for what exists (human's 2026-10-21 rule); the human's project-rules amendment of 2026-12-08 is authoritative for policy.

Human mandated this task 2026-12-08 in the Conductor chat. Release bookkeeping (CHANGELOG/VERSION/decisions) stays centralized in T-376.

## Read first

- `.agentsflower/docs/model-options.json` (current options, effort maps, policy text, `until` exclusion mechanism on codex/claude entries)
- `.agentsflower/docs/project-rules.md` (the 2026-12-08 Devin-only amendment)
- `.agentsflower/tools/route.py` (how options/tiers/cost-relevant fields are consumed; what breaks if the shape changes)
- `.agentsflower/tests/test_route.py` (catalog fixture style)
- the T-456 diff on main once merged (the dedup shape this refresh must preserve - T-456 lands first by dependency)

## Allowed files

- `.agentsflower/docs/model-options.json`
- `.agentsflower/tools/route.py`
- `.agentsflower/tests/test_route.py`
- `.agentsflower/tests/test_routing_core.py`
- `.agentsflower/tests/test_routing_scheduler.py`
- `.agentsflower/tests/test_plan_route.py`

## Do not touch

- The admission gate itself, Jev request mechanics, task files of other tasks, ledger state, `questions.md`.
- Live `devin models list` output must not be re-queried inside tests: capture it once into a test fixture during development; unit tests run offline.
- Everything else: other tools, state files, `CHANGELOG.md`, `.agentsflower/VERSION`, `.agentsflower/state/decisions.md`, remotes, pushes.

## Acceptance criteria

- [ ] D-01: every devin-tool family in the live `devin models list` is represented with correct per-effort concrete ids (including swe-2.1 and swe-2-flash families and their lightning variants); no devin catalog entry names a model id absent from the live list. Prove with a fixture-based consistency test that fails on the pre-fix catalog and passes after.
- [ ] D-02: the free/paid distinction is encoded per option/effort in a form route.py can consume, and the routing inputs presented to Jev carry it, so cost-aware choice is possible; the policy text instructs preferring free adequate options per the human's 2026-12-08 rule while keeping every available devin model eligible.
- [ ] D-03: all non-devin CLI entries (every agy option, with codex/claude already excluded) carry a working exclusion (`until` or the established mechanism) referencing the human's 2026-12-08 instruction; routing can never select them, and backup-candidate generation cannot either.
- [ ] D-04: no dangling or stale references: `prefer`, `floor`, `recommended` tiers and the policy text are internally consistent and consistent with the human's rules (incl. the floor question in the swe-2.1 era - the chosen floor/prefer values must be justified in the Result against the human's instruction, not silently inherited).
- [ ] D-05: the T-456 dedup shape (no two same-tier options resolving to the same concrete model) is preserved and its invariant test still passes; full routing test files green; no new full-suite failures beyond documented ambient flakes.

## Checks

- `python -m unittest discover -s .agentsflower/tests` - D-01, D-03, D-05
- `git diff --check` - hygiene

## Result
Outcome: completed
Change: ed65a7230a2c175836552401f4ee620554d3d4f6 on t-460-catalog-live-devin-refresh
Files:
- .agentsflower/docs/model-options.json - regenerated against the live `devin models list --format json` output captured 2026-12-09 (57 families): 83 devin options cover every live family - the swe-2.1/swe-2/swe-2-flash lines with lightning variants, adaptive, every Devin-hosted claude/gpt/gemini/kimi/glm/grok/muse/ergo/nemotron/deepseek family (fast and priority serving classes as sibling options), swe-1.6/swe-1.7, and one fusion option naming five real captured pairings; effort-bearing live ids map through `model_by_effort`, single-configuration models carry `model` + declared `tier`, bare default ids (swe-2-1, swe-2-1-lightning, deepseek-v4-1-flash-1017) stay unmapped; the stale `kimi-k3-medium` id is gone; every devin option carries `cost`; all six agy options carry `until: "2026-12-08"` with the rule reference in `what`; floor moved to `devin-swe-2.1`/high, `prefer` stays ["devin"], `recommended` rebuilt free-first; policy text documents the 2026-12-08 strict-Devin-only rule and the free-adequate preference.
- .agentsflower/tests/test_route.py - new `LiveCatalogConsistencyTests` (8 tests) with the captured `LIVE_DEVIN_CATALOG` fixture (per-family uid -> label/cost-tier) plus `LIVE_FUSION_SAMPLE` for the fusion grammar: id-in-live, full family coverage, tier-correct `model_by_effort` maps, cost vs live pricing, the exact free set, non-devin static exclusion and failover exclusion at every role/tier, cost in Jev criteria, floor/prefer/recommended consistency - on the pre-fix catalog it failed 6 tests and errored 2, on the new catalog all pass; `test_instance_policy_prefers_devin_for_developer_and_tester` updated for the new floor and the 2026-12-08 policy text.
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (959 tests, OK, skipped=6)
- `git diff --check` -> pass (clean)
Criteria:
- D-01: pass - 57/57 live devin families are represented with correct per-effort concrete ids (the swe-2.1 and swe-2-flash families and their lightning variants included); no catalog entry names a model id absent from the live list (the stale `kimi-k3-medium` id is gone); the fixture-based consistency suite failed on the pre-fix catalog (6 failures, 2 errors) and passes after; evidence: .agentsflower/docs/model-options.json .agentsflower/tests/test_route.py
- D-02: pass - `cost` is encoded per option ("free" or "paid ($in / 1M input, $out / 1M output)" from the live cost summary; fusion "paid (bills the primary's rate; the swe-2 sidekick is free)"); criterion() in .agentsflower/tools/route.py passes the `cost` fact into Jev inputs unchanged (line 404), so the routing inputs carry it, and a test proves it lands in criteria; exactly four options are free per the human's 2026-12-08 tier (the `devin` descriptor, devin-swe-2 medium/high/max, devin-swe-2-flash medium/high/max, devin-swe-2.1 all standard tiers); the policy text instructs preferring free adequate options while every live devin model stays eligible; evidence: .agentsflower/docs/model-options.json .agentsflower/tests/test_route.py
- D-03: pass - all six agy options carry `until: "2026-12-08"` plus the human's 2026-12-08 instruction referenced in `what` (the mechanism codex/claude already use); every non-devin option fails static_reason and `shared_failover_candidates` lists them only under `excluded` at every role/tier, so backup-candidate generation cannot select them either; evidence: .agentsflower/docs/model-options.json .agentsflower/tests/test_route.py
- D-04: pass - floor is `devin-swe-2.1`/high (resolves swe-2-1-high), justified against the 2026-12-08 amendment rather than silently inherited: the floor is the strongest always-available adequate default, the amendment names swe-2.1 high/max the free tier, swe-2.1 is the live flagship while swe-2 is labeled prior-generation, and a free floor inherits no spend - keeping swe-2-high would pin the floor to the older generation; `prefer` stays ["devin"] (strict Devin-only, no other CLI preferrable); `recommended` rebuilt per tier free-first (swe-2.1, swe-2, swe-2-flash) then representative paid depth, every name a real eligible devin option; policy text is internally consistent and documents the 2026-12-08 rule, the free-adequate preference, and that Devin-hosted families are Devin models, not other CLIs; evidence: .agentsflower/docs/model-options.json .agentsflower/tests/test_route.py
- D-05: pass - the T-456 dedup shape (no two same-tier options resolving to the same concrete model) is preserved and its invariant test passes on the new catalog; all routing test files green; full suite 959 tests OK (skipped=6), no new failures beyond documented ambient flakes; evidence: .agentsflower/tests/test_route.py .agentsflower/tests/test_routing_core.py .agentsflower/tests/test_routing_scheduler.py .agentsflower/tests/test_plan_route.py
Found, not fixed:
- none
Proposed memory updates:
- none
