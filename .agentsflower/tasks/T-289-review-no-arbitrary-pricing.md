# T-289: Review no arbitrary pricing (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Verifies: T-267 @ af330ae0d41de2d2b7c4fba8a4bf20cddd091a9e
Independent check: none - independent reviewer

## Goal

Independent code review of T-267's artifact at the exact SHA `af330ae0d41de2d2b7c4fba8a4bf20cddd091a9e`
in a fresh detached checkout. This is REVIEW, not functional testing:
read the diff closely and judge scope fidelity, regression coverage
quality, and hidden behavior. Report findings; do not modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - changes only inside plan_route.py, its
  test, and the provenance docs file; nothing else changed.
- [ ] R-02: No weakened or deleted tests; provenance tests genuinely
  assert sourced vs unknown vs free distinctions.
- [ ] R-03: No price claim without a source survives: the old 2.5
  catch-all and family-guess heuristics are truly removed; the unknown
  marker path cannot accidentally emit a number.
- [ ] R-04: Consumer compatibility preserved: dict shape/keys the
  consumers use still exist; `planned_cost_usd` null semantics are
  consistent for unknown prices.
- [ ] R-05: No hidden behavior: no unrelated edits, no debug leftovers,
  no fabricated pricing data, no commented-out logic.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_plan_route.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_plan_route.py"` -> pass (7 passed / 0 failed)
- `git diff --check` -> pass (clean; also `git show --check HEAD` and `git diff --check HEAD~1 HEAD` exit 0)
Supplementary evidence: .agentsflower/tasks/.runtime/T-289.evidence and full-suite.txt; review done in detached checkout at af330ae0d41de2d2b7c4fba8a4bf20cddd091a9e, working tree clean.
Criteria:
- R-01: pass - `git show --stat HEAD`: exactly 3 files changed (.agentsflower/tools/plan_route.py +276/-119 churn, .agentsflower/tests/test_plan_route.py +47/-0, .agentsflower/docs/model-pricing-sources.md +20 new); all inside Allowed files, nothing else touched. evidence: .agentsflower/tasks/.runtime/T-289.evidence
- R-02: pass - test diff is purely additive (no deleted/weakened assertions); PricingProvenanceTests genuinely separate the three cases: sourced opus returns 15.0 + price_known + source + as_of; unsourced names ("brand-new-model-9", "my-sonnet-clone" which would have hit the old sonnet heuristic, "gpt-9-ultra" which would have hit the 2.5 catch-all) assert all rate fields None + price_known False + source None; estimate asserts planned_cost_usd None vs 0.0 for a genuinely free sourced model. evidence: .agentsflower/tests/test_plan_route.py PricingProvenanceTests
- R-03: pass - the flat 2.5 catch-all return and every nonzero family-guess heuristic (opus/sonnet/argon/gemini-3.1-pro/flash/astra/gpt-5-5/sol/gpt-oss/deepseek-v4/kimi-k3 substring returns) are removed; every lookup exit now goes through _rate/_with_provenance (sourced) or `dict(PRICE_UNKNOWN)` - a copied all-None literal that cannot emit a number; estimate_task_budget guards cost on price_known and emits null. Remaining substring heuristics emit only sourced free claims ("swe-2" in m_key -> devin acu seat billing; ollama/local/free -> local inference), never an invented nonzero price; the docs file states this explicitly. evidence: .agentsflower/tools/plan_route.py lines 190-280
- R-04: pass - all consumer-used keys still exist (rate_per_1m, input_per_1m, output_per_1m, free, planned_cost_usd) with price_known/price_source/price_as_of added additively; null planned_cost_usd consistently means unknown inside the artifact, and dashboard/build.py _usage_num treats a null recorded cost as no-contribution (N/A), not $0 - verified at build.py:944-1053. Unguarded studio.py None-multiply paths confirmed real (1145-1148, 2100-2103, 2113-2116, 2169-2174) but studio.py was Do not touch and is disclosed for T-268. evidence: consumer code paths named in the criterion text
- R-05: pass - no unrelated edits, no debug prints/breakpoints, no commented-out logic, no fabricated pricing data; the "swe" table row is a faithful explicit migration of the old "swe"/"adaptive" heuristic match; docs/model-pricing-sources.md honestly discloses that kept vendor rows are pending re-verification rather than claiming fresh sourcing.
New defects (outside the task):
- pre-existing suite failure corroborated: full run gives 704 tests, 1 failure - test_install.py::test_git_init_dry_run_creates_nothing (install.py --git-init dry-run plan lacks a "git commit" action); the commit touched no install/test_install code so it fails identically by construction. evidence: .agentsflower/tasks/.runtime/T-289.evidence
- studio.py consumer risk confirmed (for T-268): lookup results with None rates reach unguarded multiplications and a `${...:.4f}` format, raising TypeError for unsourced models; also synthesize float() on stored null planned_cost_usd at studio.py:1041 and the `or 0.0` fold at 2317 silently counts unknown as zero contribution.
- observation, inside the diff but minor: _with_provenance sets as_of=None when an operator-declared pricing entry omits as_of, so a known price can surface without its as-of date (source still names the declaring file); residual "swe-2" substring match is a family guess that emits a documented free claim, not an arbitrary price.
Cannot verify, needs:
- none - all criteria checked against the diff and consumers.
Proposed memory updates:
- known-issues.md: test_install.py::test_git_init_dry_run_creates_nothing fails on main as of 2026-11-12 (pre-existing, reproduced on the T-267 commit; failure is in install.py --git-init dry-run planning, unrelated to pricing).
