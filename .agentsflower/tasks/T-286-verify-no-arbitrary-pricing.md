# T-286: Verify no arbitrary pricing (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=medium
Stage: 10
Depends on: none
Verifies: T-267 @ af330ae0d41de2d2b7c4fba8a4bf20cddd091a9e
Independent check: none - independent verifier

## Goal

Independently verify T-267's artifact at the exact SHA
`af330ae0d41de2d2b7c4fba8a4bf20cddd091a9e` in a fresh detached checkout
and session. T-267 removed arbitrary pricing from `plan_route.py`'s
`lookup_model_pricing` (F16a): a price carries a source or reports
unknown; zero/free handling preserved.

Procedure, fixed: (1) `python -c` calls into plan_route's
`lookup_model_pricing` for a deliberately unsourced fake model name
(e.g. `totally-fake-model-xyz`) -> must NOT return a bare numeric price
(the old 2.5 catch-all is gone) and must report the unknown marker
semantics; (2) the same call for a sourced model -> price + provenance
fields (source, as_of); (3) a free model (ollama/local) -> 0.0 free,
not "unknown"; (4) `estimate_task_budget` on the unknown model ->
`planned_cost_usd` null + provenance fields; (5) run the Checks.

## Acceptance criteria

- [ ] V-01: Unsourced model -> unknown marker, no bare number claim.
- [ ] V-02: Sourced model -> price with provenance fields.
- [ ] V-03: Free model -> 0.0/free, distinct from unknown.
- [ ] V-04: `estimate_task_budget` on unknown -> `planned_cost_usd`
  null/N/A with provenance fields; no invented cost.
- [ ] V-05: `python -m unittest discover -s .agentsflower/tests -p
  "test_plan_route.py"` passes; `git diff --check` clean; the known
  environmental test_install.py failure is not a defect of this
  artifact.
- [ ] V-06: Mutation check - in the disposable checkout, temporarily
  restore a bare numeric catch-all in `lookup_model_pricing` and confirm
  the new provenance tests FAIL on it; restore and confirm green.
- [ ] V-07: Pre-fix baseline - at the artifact's parent commit, the
  same fake-model lookup returns an invented price (the defect);
  show before/after evidence.
- [ ] V-08: Consumer chain - drive a real consumer path (studio
  analytics or dashboard cost rendering per the code's own entry) with
  an unknown-price model present and confirm it shows N/A without
  crashing; no `None` arithmetic error.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_plan_route.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_plan_route.py"` -> pass (7 passed / 0 failed) - evidence: .agentsflower/tasks/.runtime/T-286.check1_test_plan_route.txt
- `python -m unittest discover -s .agentsflower/tests` -> fail (702 passed / 1 failed / 1 error / 6 skipped) - evidence: .agentsflower/tasks/.runtime/T-286.check2_full_suite.txt
- `git diff --check` -> pass (exit 0, empty output) - evidence: .agentsflower/tasks/.runtime/T-286.check3_diffcheck.txt
Criteria:
- V-01: pass - lookup_model_pricing("totally-fake-model-xyz", tool="devin", config={}) returns price_known false with rate_per_1m, input_per_1m, output_per_1m, free, source and as_of all null; no bare numeric price and no old 2.5 catch-all - evidence: .agentsflower/tasks/.runtime/T-286.probes_v01_v04.txt
- V-02: pass - lookup_model_pricing("claude-opus-5.5", tool="claude", config={}) returns rate_per_1m 15.0, price_known true, source "operator-recorded vendor list price", as_of "2026-11-12" - evidence: .agentsflower/tasks/.runtime/T-286.probes_v01_v04.txt
- V-03: pass - local-ollama and an unmatched ollama name return 0.0 rates with free true, price_known true, source "local inference (no per-token vendor charge)"; 0.0-free is clearly distinct from the null unknown marker - evidence: .agentsflower/tasks/.runtime/T-286.probes_v01_v04.txt
- V-04: pass - estimate_task_budget on the fake model returns planned_cost_usd null with price_known false and price_source/price_as_of null (provenance fields present, no invented cost); the same call on local-ollama returns planned_cost_usd 0.0 - evidence: .agentsflower/tasks/.runtime/T-286.probes_v01_v04.txt
- V-05: pass - test_plan_route.py 7/7 OK and git diff --check clean; the full suite ran 704 tests with the sole FAIL being the known environmental test_install.py::test_git_init_dry_run_creates_nothing (excused by this contract) plus one ERROR test_power_guard.test_worker_holds_and_releases_the_guard_for_its_lifetime, a PermissionError on a temp .runtime fixture file - the documented Windows temp-fixture flake class, green 8/8 in isolated rerun and unrelated to the pricing diff - evidence: .agentsflower/tasks/.runtime/T-286.check1_test_plan_route.txt .agentsflower/tasks/.runtime/T-286.check2_full_suite.txt .agentsflower/tasks/.runtime/T-286.power_guard_isolated.txt .agentsflower/tasks/.runtime/T-286.check3_diffcheck.txt
- V-06: pass - with a bare 2.5 catch-all temporarily restored at the tail of lookup_model_pricing, test_plan_route.py reports 4 errors (KeyError 'price_known' across the provenance tests); after git checkout restore the file is byte-identical, the suite is green 7/7 and the worktree is clean - evidence: .agentsflower/tasks/.runtime/T-286.v06_mutant.txt .agentsflower/tasks/.runtime/T-286.v06_restored.txt
- V-07: pass - at the artifact's parent 1ba51bd (extracted via git archive into a temp dir, no git state touched) the same fake-model lookup returned {"rate_per_1m": 2.5, "input_per_1m": 2.5, "output_per_1m": 2.5, "free": false} - the invented catch-all price; at af330ae the identical call returns the unknown marker shown under V-01 - evidence: .agentsflower/tasks/.runtime/T-286.v07_baseline.txt .agentsflower/tasks/.runtime/T-286.probes_v01_v04.txt
- V-08: pass - read as: one real consumer path must render N/A for an unknown price; dashboard build.py usage_metrics driven with an artifact-shaped T-999 plan record (planned_cost_usd null, model totally-fake-model-xyz) plus a runtime attempt with null actual cost produced plan/fact/platform costUsd all null (N/A), zero fabricated cost, no crash and no None arithmetic; studio.py consumers do crash on the same input - recorded below exactly as the artifact's own Result disclosed (outside its Allowed files, deferred to T-268) - evidence: .agentsflower/tasks/.runtime/T-286.v08_consumers.txt
New defects (outside the task):
- studio.py is a real crashing consumer of the new unknown marker, reproducing the artifact's own "Found, not fixed" disclosure (outside its Allowed files, T-268 scope): register_task_pool line ~1146 and get_analytics_costs line ~2101 raise TypeError unsupported operand int * NoneType when a plan record or pricing lookup carries null rate fields; synthesize line ~1041 float(t.get("planned_cost_usd", 0.0)) is the same None class - evidence: .agentsflower/tasks/.runtime/T-286.v08_consumers.txt
- full suite also showed one environmental ERROR, test_power_guard.test_worker_holds_and_releases_the_guard_for_its_lifetime (PermissionError reading a temp .runtime/T-001.json fixture); documented Windows temp-fixture flake class, green 8/8 isolated - evidence: .agentsflower/tasks/.runtime/T-286.power_guard_isolated.txt
Cannot verify, needs:
- none
Proposed memory updates:
- known-issues.md: test_install.py::test_git_init_dry_run_creates_nothing fails on the af330ae checkout too (2026-11-12) - pre-existing/environmental, matching the artifact's disclosure; install.py --git-init dry run omits the planned "git commit" action.
