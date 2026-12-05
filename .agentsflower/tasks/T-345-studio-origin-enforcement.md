# T-345: Studio Origin enforcement (F15a, decomposed)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-348
Independent check: tester
Branch: t-345-studio-origin-enforcement
Worktree: E:/Projects/AgentFlow/worktrees/t-345-studio-origin-enforcement
Resume: 2fd1e2870802d70d951d884321327dfd2d76a5f3

## Goal

Leaf of T-265 (Jev Hard 1.77 -> decomposed: T-345 + T-346).
`StudioHandler` accepts POSTs with no Origin validation (studio.py
~lines 3838-3847): any website can drive-by CSRF the local API.

This leaf: enforce Origin policy on the mutating surface. A request
carrying an Origin that is not the Studio's own loopback origin must be
refused BEFORE the handler mutates anything, with a diagnosable refusal
status/message. Requests without an Origin header (curl/local tools)
and requests from the Studio's own origin keep working exactly as
before - do not break the existing non-browser local workflow.

Host-header enforcement and CORS header tightening belong to T-346 -
do not touch them here except where the Origin check must coexist.

## Read first

- `.agentsflower/tools/studio.py` StudioHandler: do_GET/do_POST dispatch,
  how Origin is (not) checked (~3838-3847)
- `.agentsflower/tests/test_studio.py` for handler fixtures

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Host-header policy and CORS header values (T-346); endpoint
  semantics/payloads for allowed requests; the 127.0.0.1 bind; frontend
  files; other tools; state files.

## Acceptance criteria

- [ ] O-01: A POST with a foreign Origin -> refused before any mutation,
  with a diagnosable refusal status/message.
- [ ] O-02: A POST/GET from the Studio's own loopback origin and
  requests without an Origin header work exactly as before.
- [ ] O-03: Regression coverage executes a nonzero foreign-Origin
  refusal case plus a same-origin/no-Origin acceptance case.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: 549a9ed590cf1a4893b20807d291a8ac95ec1ff8 on t-345-studio-origin-enforcement
Files:
- .agentsflower/tools/studio.py - added StudioHandler._origin_allowed and a gate at the top of do_POST: a POST whose Origin is not loopback host + bound port is refused 403 before any mutation; missing or empty Origin stays allowed
- .agentsflower/tests/test_studio.py - api() gained an optional Origin header; new TestOriginEnforcement covers foreign, wrong-loopback-port and null Origin refusals plus same-origin and no-Origin pass-through; attempt 2: StudioApiCase.setUp now patch.dicts AGENTFLOW_MACHINE_STATE_DIR to a per-test TemporaryDirectory (the test_approval.py / test_failover.py / test_dispatch.py pattern), so _apply_quota_hold never reads the machine's real quota registry and the three probe tests that saw a real codex hold as "limited" are hermetic again
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (184 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> pass (917 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- O-01: pass - a POST with a foreign Origin returns 403 {"ok": false, "error": "refused: Origin '<value>' is not the Studio's loopback origin"} before do_POST reaches any endpoint; test asserts an authorized /api/project/create under Origin https://drive-by.example leaves no .agentsflower behind; a loopback origin on a different port and Origin "null" are refused the same way. evidence: .agentsflower/tools/studio.py .agentsflower/tests/test_studio.py
- O-02: pass - POSTs with Origin http://127.0.0.1:<bound port> or http://localhost:<bound port>, and requests with no Origin header, reach dispatch unchanged (asserted via the 404 Unknown API endpoint response); GET/OPTIONS are untouched and the 179 pre-existing test_studio tests stay green. evidence: .agentsflower/tools/studio.py .agentsflower/tests/test_studio.py
- O-03: pass - TestOriginEnforcement executes three nonzero foreign-Origin refusal cases and same-origin/no-Origin acceptance cases. evidence: .agentsflower/tests/test_studio.py
Found, not fixed:
- test_route.py (test_routing_selection_excludes_deactivated_platform_and_model) and test_plan_route.py (5 PlanningRouteTests cases) carry the same non-hermetic read of the real AGENTFLOW_MACHINE_STATE_DIR registry the attempt-2 fix removed from test_studio.py: all 6 failed while the machine codex/agy hold was active (limited until 2026-11-16T08:17:26Z), all pass against an empty registry and after expiry. Outside this task's Allowed files - a follow-up should apply the same patch.dict isolation there.
- Host-header enforcement and CORS header values (Access-Control-Allow-Origin: * is still sent, also on refusals) remain open - explicitly deferred to T-346 per the task's Do not touch.
Proposed memory updates:
- known-issues: test_route.py and test_plan_route.py are not hermetic to the machine quota registry (same defect class attempt 2 fixed in test_studio.py)
