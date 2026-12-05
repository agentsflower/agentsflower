# T-438: Re-verify studio Origin + test hermeticity (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-345
Independent check: none
Branch: t-438-verify-t345-att2
Worktree: E:/Projects/AgentFlow/worktrees/t-438-verify-t345-att2
Resume: none
Verifies: T-345 @ 549a9ed590cf1a4893b20807d291a8ac95ec1ff8

## Goal

Independently verify T-345 artifact 549a9ed590cf1a4893b20807d291a8ac95ec1ff8: the Studio server refuses POSTs
carrying a non-loopback Origin while same-origin and no-Origin POSTs and all
GET/OPTIONS traffic still work, AND the studio test suite is hermetic to the
machine's real quota registry (a real codex/agy quota hold must not change any
test outcome). In a checkout of 549a9ed590cf1a4893b20807d291a8ac95ec1ff8: boot the real server on an ephemeral port and
drive real HTTP requests with crafted Origin headers (foreign host, loopback host
on a different port, "null", correct origin, absent); then simulate a machine quota
hold (e.g. a tool-limits/machine-state registry with an active hold on codex) and
run the probe tests to confirm they still report "active". Do not just re-run the
developer tests.

## Read first

- `.agentsflower/tasks/T-345-studio-origin-enforcement.md` (contract under test, Result at 549a9ed590cf1a4893b20807d291a8ac95ec1ff8)
- `.agentsflower/tools/studio.py` (StudioHandler._origin_allowed, do_POST gate)
- `.agentsflower/tests/test_studio.py` (TestOriginEnforcement, StudioApiCase)

## Allowed files

- `.agentsflower/tasks/.runtime/T-438.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of 549a9ed590cf1a4893b20807d291a8ac95ec1ff8)

## Acceptance criteria

- V-01: [functional] real server: POST with a foreign Origin is refused 403 before any endpoint side effect
- V-02: [functional] loopback-host-on-different-port and Origin "null" refused; absent Origin passes; same-origin POST reaches dispatch; GET/OPTIONS unchanged
- V-03: [functional] hermeticity: with a simulated active quota hold on a platform, the probe tests still pass (the suite must not read the real registry)
- V-04: [functional] suite passes at 549a9ed590cf1a4893b20807d291a8ac95ec1ff8; record pass/fail counts

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (184 passed / 0 failed) at 549a9ed590cf1a4893b20807d291a8ac95ec1ff8, detached-HEAD disposable checkout, worktree clean afterwards
Criteria:
- V-01: pass - real `studio.py --port` subprocess on 127.0.0.1:52332: POST /api/project/create {path: absent-temp-dir, authorized: true} with Origin https://drive-by.example -> HTTP 403 {"ok": false, "error": "refused: Origin 'https://drive-by.example' is not the Studio's loopback origin"}; the target dir was never created, so the refusal preceded even mkdir/install.py (no endpoint side effect). evidence: .agentsflower/tasks/.runtime/T-438.evidence/T-438.functional-origin-matrix.txt
- V-02: pass - same real server: Origin http://127.0.0.1:52333 and http://localhost:52333 (loopback host, wrong port) -> 403; Origin "null" -> 403; portless http://127.0.0.1 (defaults :80) -> 403; suffix spoof http://localhost.evil.com:52332 -> 403. Same-origin POSTs http://127.0.0.1:52332 and http://localhost:52332 reach dispatch (404 Unknown API endpoint on a bogus path; a no-Origin POST to /api/project/create reaches endpoint logic -> 400). GET /api/status with foreign Origin -> 200 unchanged; OPTIONS with foreign Origin -> 204 unchanged. Note: the gate is scheme-agnostic (https loopback origin on the bound port is also allowed) - consistent with the criterion's loopback-host-plus-port reading and harmless to the drive-by threat model. evidence: .agentsflower/tasks/.runtime/T-438.evidence/T-438.functional-origin-matrix.txt .agentsflower/tasks/.runtime/T-438.evidence/T-438.drive_origin_checks.py
- V-03: pass - built a simulated machine registry (limits: codex + agy, until now+6h) and proved it live through the real read path: with AGENTFLOW_MACHINE_STATE_DIR pointing at it, machine_capacity.limit_until(codex|agy) returns a future datetime, studio._apply_quota_hold flips an "active" payload to "limited", and studio._single_platform_probe("codex") reports "limited". Under that same poisoned env var the four status-asserting probe tests all pass (codex/agy still "active" via the per-test patch.dict isolation) and the full suite stays green. evidence: .agentsflower/tasks/.runtime/T-438.evidence/T-438.poison-sanity.txt .agentsflower/tasks/.runtime/T-438.evidence/T-438.poisoned-env-probe-tests.txt .agentsflower/tasks/.runtime/T-438.evidence/T-438.poisoned-env-suite.txt
- V-04: pass - `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` at 549a9ed590cf1a4893b20807d291a8ac95ec1ff8: Ran 184 tests, OK, 0 failures (95.6s); identical 184/0 result under the poisoned env (96.0s). evidence: .agentsflower/tasks/.runtime/T-438.evidence/T-438.check-test_studio-suite.txt .agentsflower/tasks/.runtime/T-438.evidence/T-438.poisoned-env-suite.txt
New defects (outside the task):
- none found in this artifact; the developer-disclosed non-hermetic reads in test_route.py / test_plan_route.py (T-345 "Found, not fixed") remain open and are already in known-issues
Cannot verify, needs:
- nothing blocked; the machine's real registry currently holds no active limit (limits: {}), so hermeticity was proven against a simulated active codex+agy hold delivered through the same AGENTFLOW_MACHINE_STATE_DIR/state_dir() read path the real registry uses
Proposed memory updates:
- none new
