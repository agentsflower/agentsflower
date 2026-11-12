# T-267: No arbitrary pricing (F16a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-267-no-arbitrary-pricing
Worktree: E:/Projects/AgentFlow/worktrees/t-267-no-arbitrary-pricing
Resume: none

## Goal

Stop plan_route.py from quoting invented prices. `MODEL_PRICING_USD_PER_1M`
is a hand-maintained table that prices every SWE-2 model at 0.0 (an
implicit "SWE is free" claim) and dozens of argon/gpt-6.x models at a flat
2.5 USD/1M tokens with no source - stale vendor numbers presented as fact.
A caller (estimate output, quota math, a report) must not get an arbitrary
tariff. Give each price a provenance: a documented source + as-of date, or
report the price as `unknown`/`None` so estimates clearly say "price
unknown" instead of silently using 0.0 or 2.5. Prices with no source are
not reported; a sourced price may stay if it names its source and date.
Check every consumer of the table (estimate/plan outputs, studio analytics,
dashboard) so an unknown price surfaces as unknown/N/A rather than $0 or a
made-up figure.

## Read first

- `.agentsflower/tools/plan_route.py` (lookup_model_pricing and all
  MODEL_PRICING_USD_PER_1M consumers)
- `.agentsflower/tools/studio.py` analytics surfaces that render cost
- `.agentsflower/dashboard/build.py` if it renders price/cost
- `.agentsflower/tests/test_plan_route.py`

## Allowed files

- `.agentsflower/tools/plan_route.py`
- `.agentsflower/tests/test_plan_route.py`
- `.agentsflower/docs/` (only if a pricing-source note is added)

## Do not touch

- `studio.py`, `dashboard/build.py` - flag their consumers in the Result if
  they mis-display unknown prices; that fix is T-268's scope.
- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] P-01: `lookup_model_pricing` (or its replacement) returns a sourced
  price or an explicit unknown marker - never a bare 2.5 or 0.0 claim for
  an unsourced model; the result shape keeps consumers working.
- [ ] P-02: Every kept price names its source and as-of date (comment,
  doc, or data field); unsourced entries are not surfaced as real prices.
- [ ] P-03: Estimate/plan outputs distinguish unknown price from free -
  "price unknown" or N/A, never $0.00-by-silence.
- [ ] P-04: Regression coverage executes nonzero cases: sourced price
  returned, unsourced model -> unknown marker, consumer renders unknown
  distinctly from zero.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_plan_route.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: af330ae on t-267-no-arbitrary-pricing
Files:
- .agentsflower/tools/plan_route.py - MODEL_PRICING_USD_PER_1M rows now carry (rate, source) with table-level as_of; new PRICE_UNKNOWN marker, _rate and _with_provenance helpers; lookup_model_pricing returns a sourced price or the unknown marker, family-guess heuristics and the 2.5 catch-all removed; estimate_task_budget emits planned_cost_usd null + price_known/price_source/price_as_of for unknown
- .agentsflower/tests/test_plan_route.py - PricingProvenanceTests: sourced provenance, unsourced->unknown marker, unknown-vs-free estimate, operator-declared source
- .agentsflower/docs/model-pricing-sources.md - provenance legend for source labels and as_of semantics (added)
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_plan_route.py"` -> pass (7 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> fail (703 passed / 1 failed / 6 skipped) - sole failure test_install.py::test_git_init_dry_run_creates_nothing is pre-existing: reproduced identically on the base commit with this change stashed
- `git diff --check` -> pass
Criteria:
- P-01: pass - lookup_model_pricing returns _rate()/_with_provenance() dicts (price_known True + source + as_of) or dict(PRICE_UNKNOWN); unsourced models never get a bare 2.5 or 0.0 claim; same dict keys keep consumers working - .agentsflower/tools/plan_route.py lookup_model_pricing
- P-02: pass - every kept price names its source and as-of date as data fields on the returned dict; source legend documented in .agentsflower/docs/model-pricing-sources.md
- P-03: pass - estimate_task_budget/recommend emit planned_cost_usd null + price_known false + rate fields null for unknown (N/A), versus 0.0 only for genuinely free sourced entries - .agentsflower/tools/plan_route.py estimate_task_budget
- P-04: pass - PricingProvenanceTests in .agentsflower/tests/test_plan_route.py execute sourced-price, unsourced->unknown, and unknown-vs-free-estimate cases plus operator-declared source stamping
Found, not fixed:
- test_install.py::test_git_init_dry_run_creates_nothing fails on the base commit too (--git-init dry-run plan.actions lacks a "git commit" entry); pre-existing, outside Allowed files.
- studio.py consumers of an unknown lookup (outside Allowed files, T-268 scope): register_task_pool computes cost via pricing_info["input_per_1m"] and formats `Planned cost USD: ${...:.4f}` (TypeError on None); synthesize sums float(t["planned_cost_usd"]); /api/analytics/costs multiplies recorded tokens by rate fields. For unsourced models these paths will crash/mis-display until guarded.
- dashboard/build.py usage_metrics treats a null recorded cost as no-contribution (N/A aggregate), not $0 - no mis-display found there.
Proposed memory updates:
- known-issues.md: test_install.py::test_git_init_dry_run_creates_nothing is failing on main as of 2026-11-12 (pre-existing, unrelated to T-267); install.py --git-init dry run omits the planned "git commit" action.
