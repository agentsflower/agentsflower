# T-436: Verify studio Origin enforcement (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-345
Independent check: none
Branch: t-436-verify-t345-functional
Worktree: E:/Projects/AgentFlow/worktrees/t-436-verify-t345-functional
Resume: none
Verifies: T-345 @ 549a9ed590cf1a4893b20807d291a8ac95ec1ff8

## Goal

Independently verify T-345 artifact 549a9ed590cf1a4893b20807d291a8ac95ec1ff8: the Studio server refuses POSTs
carrying a non-loopback Origin while same-origin and no-Origin POSTs and all
GET/OPTIONS traffic still work. In a checkout of 549a9ed590cf1a4893b20807d291a8ac95ec1ff8, boot the real server on an
ephemeral port and drive real HTTP requests with crafted Origin headers (foreign
host, loopback host on a different port, "null", correct origin, absent) - do not
just re-run the developer tests.

## Read first

- `.agentsflower/tasks/T-345-studio-origin-enforcement.md` (contract under test, Result at 549a9ed590cf1a4893b20807d291a8ac95ec1ff8)
- `.agentsflower/tools/studio.py` (StudioHandler._origin_allowed, do_POST gate)
- `.agentsflower/tests/test_studio.py` (TestOriginEnforcement)

## Allowed files

- `.agentsflower/tasks/.runtime/T-436.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of 549a9ed590cf1a4893b20807d291a8ac95ec1ff8)

## Acceptance criteria

- V-01: [functional] real server: POST with a foreign Origin is refused 403 before any endpoint runs (verify no side effect happened, e.g. no state file written)
- V-02: [functional] loopback-host-on-different-port and Origin "null" are refused; absent Origin passes through to normal dispatch
- V-03: [functional] same-origin POST (loopback host + bound port) reaches dispatch; GET and OPTIONS behave unchanged regardless of Origin
- V-04: [functional] suite passes at 549a9ed590cf1a4893b20807d291a8ac95ec1ff8; record pass/fail counts

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (184 passed / 0 failed, 125.5s, exit 0)
Criteria:
- V-01: pass - real server booted via `python .agentsflower/tools/studio.py --port <ephemeral>` (bound 127.0.0.1:49983); POST /api/project/create with Origin https://drive-by.example and body {path, authorized: true} returned 403 {"ok": false, "error": "refused: Origin 'https://drive-by.example' is not the Studio's loopback origin"} and the target dir was never created (victim_exists=False); POST /api/project/attach under the same foreign Origin returned 403 and .agentsflower/state/attached_projects.json stayed byte-identical. Refusal precedes any endpoint side effect. evidence: .agentsflower/tasks/.runtime/T-436.evidence/T-436.functional_origin_matrix.txt .agentsflower/tasks/.runtime/T-436.evidence/T-436.drive_origin.py
- V-02: pass - POST with Origin http://127.0.0.1:49984 (loopback host, different port) -> 403 refused; Origin "null" -> 403 refused; POST with no Origin header -> 404 "Unknown API endpoint" (reached dispatch). evidence: .agentsflower/tasks/.runtime/T-436.evidence/T-436.functional_origin_matrix.txt
- V-03: pass - POST with Origin http://127.0.0.1:49983 and http://localhost:49983 both reach dispatch (404 Unknown API endpoint); GET /api/status returns 200 ok:true both with a foreign Origin and with none; OPTIONS with a foreign Origin returns 204. evidence: .agentsflower/tasks/.runtime/T-436.evidence/T-436.functional_origin_matrix.txt
- V-04: pass - suite green at 549a9ed590cf1a4893b20807d291a8ac95ec1ff8: 184 ran, 0 failed (OK), verbatim command in a detached checkout of the artifact. evidence: .agentsflower/tasks/.runtime/T-436.evidence/T-436.check1_test_studio.txt
New defects (outside the task):
- none. Informational only: _origin_allowed matches hostname-in-allowlist plus numeric bound port, so https://127.0.0.1:<bound port> and http://[::1]:<bound port> also reach dispatch (server is plain HTTP on 127.0.0.1, so neither can be a real page origin here); Access-Control-Allow-Origin: * is still emitted on refusals - both already disclosed/deferred to T-346 in the T-345 Result.
Cannot verify, needs:
- nothing
Proposed memory updates:
- none
