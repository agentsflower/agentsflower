# T-417: Verify default worker model (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-246 @ e0f2e9c2dbc6a2255cb613efbfbb377135dbcd93
Independent check: none - independent verifier

## Goal

Independently verify T-246's artifact at the exact SHA
`e0f2e9c2dbc6a2255cb613efbfbb377135dbcd93` in a fresh detached checkout and session.
T-246 adds resolve_task_worker_model +
_executable_backend: a model-less task inherits the
configured default_worker_model (tool+model pair, else the
devin/swe-2-high floor); explicit models pass through; a
default on a non-executable backend or project-deactivated
pick is never applied silently - the nearest activated
fallback substitutes with a model_warning (kept pick +
warning when nothing qualifies). Also fixes pool
registration crashing on unpriced models.

Procedure, fixed: (1) read `git show e0f2e9c2dbc6a2255cb613efbfbb377135dbcd93` -
studio.py and test_studio.py only; (2) run test_studio.py
green; (3) independently POST /api/task/pool/register with
a model-less task against a configured default - confirm
the inherited pair lands in the contract header, response
and plan.json; (4) repeat with an explicit model - confirm
passthrough; (5) configure a deactivated or catalogue-only
default - confirm the nearest activated fallback + visible
model_warning (or kept pick + warning when nothing
qualifies); (6) register a pool on an unpriced model -
confirm no crash and "unknown" cost.

## Acceptance criteria

- [ ] V-01: Model-less payload inherits the configured
  default end-to-end; floor applies when unconfigured.
- [ ] V-02: Explicit model always wins over the default.
- [ ] V-03: Disabled/unsupported defaults are refused
  visibly (fallback + warning or kept + warning).
- [ ] V-04: Unpriced models no longer crash registration;
  checks execute real endpoint paths.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (157 passed / 0 failed, 111.8s, detached HEAD e0f2e9c)
- `git diff --check` -> pass (clean, no whitespace errors)
Criteria:
- V-01: pass - real POST to the pool register endpoint on a live StudioHandler: a model-less task against a configured default inherited the configured tool+model pair in response, contract header and plan.json with no warning; an unconfigured project inherited the devin floor pair. - evidence: .agentsflower/tasks/.runtime/T-417.evidence/T-417.t417-driver-output.log .agentsflower/tasks/.runtime/T-417.evidence/T-417.p1-modless-default-response.json .agentsflower/tasks/.runtime/T-417.evidence/T-417.p1-modless-default-contract.md .agentsflower/tasks/.runtime/T-417.evidence/T-417.p1-modless-default-plan.json .agentsflower/tasks/.runtime/T-417.evidence/T-417.p2-modless-floor-response.json .agentsflower/tasks/.runtime/T-417.evidence/T-417.p2-modless-floor-contract.md .agentsflower/tasks/.runtime/T-417.evidence/T-417.p2-modless-floor-plan.json
- V-02: pass - an explicit devin model was kept unchanged over a configured ollama default in response and contract; no model_warning. - evidence: .agentsflower/tasks/.runtime/T-417.evidence/T-417.p3-explicit-response.json .agentsflower/tasks/.runtime/T-417.evidence/T-417.p3-explicit-contract.md .agentsflower/tasks/.runtime/T-417.evidence/T-417.p3-explicit-plan.json
- V-03: pass - a deactivated swe-2-high default was substituted by the nearest activated swe-2-max with a visible substitution warning in response and plan.json; an unreachable catalogue default was substituted by the activated floor pair with a no-executable-backend warning; a bogus ghost model with all backends off kept its pick with the no-activated-fallback warning. - evidence: .agentsflower/tasks/.runtime/T-417.evidence/T-417.p4-deactivated-response.json .agentsflower/tasks/.runtime/T-417.evidence/T-417.p4-deactivated-contract.md .agentsflower/tasks/.runtime/T-417.evidence/T-417.p5-catalogue-response.json .agentsflower/tasks/.runtime/T-417.evidence/T-417.p6-dead-response.json .agentsflower/tasks/.runtime/T-417.evidence/T-417.t417-driver-output.log
- V-04: pass - pool register on an unpriced model returned HTTP 200 ok (no crash); planned_cost_usd is null in response and plan.json; the contract line reads Planned cost USD: unknown. Checks exercised the real endpoint path via the driver script. - evidence: .agentsflower/tasks/.runtime/T-417.evidence/T-417.p7-unpriced-response.json .agentsflower/tasks/.runtime/T-417.evidence/T-417.p7-unpriced-contract.md .agentsflower/tasks/.runtime/T-417.evidence/T-417.p7-unpriced-plan.json .agentsflower/tasks/.runtime/T-417.evidence/T-417.t417_driver.py
New defects (outside the task):
- none observed
Cannot verify, needs:
- nothing; all criteria verified with real endpoint calls in a detached checkout of e0f2e9c
Proposed memory updates:
- none
