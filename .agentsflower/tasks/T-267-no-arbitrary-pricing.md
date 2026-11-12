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
