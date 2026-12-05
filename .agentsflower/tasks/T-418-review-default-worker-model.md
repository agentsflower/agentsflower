# T-418: Review default worker model (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-246 @ e0f2e9c2dbc6a2255cb613efbfbb377135dbcd93
Independent check: none - independent reviewer

## Goal

Review-only verification of T-246's artifact at the exact
SHA `e0f2e9c2dbc6a2255cb613efbfbb377135dbcd93` in a fresh detached checkout and
session. Do not modify anything.

Read `git show e0f2e9c2dbc6a2255cb613efbfbb377135dbcd93` (studio.py
resolve_task_worker_model + _executable_backend +
registration wiring + four test_studio.py tests) and
check each item:

- Resolution: confirm a model-less task inherits the
  configured (tool, model) pair and an explicit model
  passes through unchanged; the devin/swe-2-high floor is
  the last resort.
- Safety: confirm a default on a non-executable backend
  or a project-deactivated pick is never applied silently
  - the fallback substitution plus model_warning path is
  real, and nothing can land a disabled model on a
  contract without a warning.
- Crash fix: confirm planned_cost_usd None no longer
  breaks registration and the header prints "unknown".
- Consistency: confirm register_task_pool and
  /api/task/create both go through the same resolution.
- Tests: confirm the four new tests exercise real
  endpoint registration for default, explicit and
  refusal cases.
- Scope: git show --stat names only the two allowed
  files.
- Honesty: spot-check the Result claims and both
  Found-not-fixed disclosures against the code.

## Acceptance criteria

- [ ] R-01: Inheritance and explicit passthrough correct.
- [ ] R-02: Disabled/unsupported defaults cannot apply
  silently; warning path real.
- [ ] R-03: Unpriced-model registration crash fixed.
- [ ] R-04: Both write paths share the same resolution.
- [ ] R-05: Diff scope two files; no Result claim
  contradicts code; disclosures accurate.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (exit 0 on clean detached checkout e0f2e9c; also `git diff e0f2e9c~1 e0f2e9c --check` exit 0 on the artifact diff)
Criteria:
- R-01: pass - studio.py:3420 resolve_task_worker_model: a model-less task reads get_default_worker_model(flow_root) and applies the configured (tool, model) pair; no configured default falls to the devin/swe-2-high floor last. An explicit model skips the `if not model:` block entirely and reaches only admission (enforce_project_model_whitelist), so it passes through unchanged when allowed. Live proof: test_register_pool_applies_configured_default_to_model_less_task (ollama/qwen2.5-coder in contract header, response and plan.json) and test_register_pool_keeps_explicit_model_over_default (devin/gpt-5-5-high survives an ollama default), both via real POST /api/task/pool/register. Corner noted, not a violation: a task declaring tool-but-no-model keeps its tool and inherits only the default's model (`tool or default.get("tool")`) - a mixed pair is possible, same class as the pre-T-246 behavior.
- R-02: pass - _executable_backend (studio.py:3408) returns False for tools outside _PLATFORM_PROBES whose provider config is absent or reachable is False (catalogue-only); resolve_task_worker_model then substitutes project_model_fallback's activated pick with a "no executable backend; substituted ..." warning, or keeps the pick with "no executable backend and no activated fallback is configured". A deactivated pick is caught by the unconditional final enforce_project_model_whitelist call (substitute + warning, or keep + warning). Tests proves both refusal classes end-to-end with model_warning on the response and plan.json; warnings always land, never a silent apply.
- R-03: pass - studio.py:1183-1189: when pricing_info input_per_1m/output_per_1m is None (PRICE_UNKNOWN shape confirmed in plan_route.py:35-43), planned_cost_usd stays None; header line at studio.py:1234 prints "unknown"; plan_record stores null. Old code would TypeError on `None * tokens`. Reader side (studio.py:438-442) regex-finds no digits in "unknown" and stays None - no new crash.
- R-04: pass - register_task_pool (studio.py:1139) and /api/task/create (studio.py:4532) both call resolve_task_worker_model(target_root, flow_root, ...) with flow_root derived identically (`get_project_flow_root(target_root) or target_root / ".agentsflower"`); same resolution on both write paths.
- R-05: pass - `git show --stat e0f2e9c` names only .agentsflower/tools/studio.py and .agentsflower/tests/test_studio.py, both inside T-246's Allowed files. Every Result claim verified against code: resolution wiring, warning surfacing in /api/task/create response (studio.py:4620-4623), crash fix, four tests. Full suite rerun reproduced the claimed count exactly: 877 tests, OK (skipped=6). Disclosure (a) accurate: project_model_fallback.executable() (studio.py:3360-3363) treats an unknown-platform key as executable ({}.get("reachable") is not False), offers the pick back as its own fallback, resolve detects the identity and reports "no activated fallback". Disclosure (b) accurate: /api/task/create writes no plan.json and no model_warning line in the task file (studio.py:4551-4602); only the JSON response carries model_warning.
New defects (outside the task):
- Same crash class T-246 fixed still live in the synthesis aggregation: studio.py:1080 `float(t.get("planned_cost_usd", 0.0))` raises TypeError when a draft task's planned_cost_usd is None (unpriced model, e.g. request model openai/gpt-4o on openrouter) - /api/task/synthesize 500s, and synthesize+register crashes before reaching the fixed registration path. Repro: .agentsflower/tasks/.runtime/T-418.evidence/synthesize-unpriced-repro.txt (TypeError confirmed). Pre-existing - line untouched by e0f2e9c.
- Explicit (non-default) pick on a catalogue-only provider (reachable: False) is still applied silently: _executable_backend guards only the default-inheritance branch; enforce_project_model_whitelist checks activation flags, not provider reachability. Pre-existing admission gap, unchanged by T-246.
Cannot verify, needs:
- none
Proposed memory updates:
- none
