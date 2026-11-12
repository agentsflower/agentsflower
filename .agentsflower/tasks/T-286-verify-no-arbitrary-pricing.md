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
