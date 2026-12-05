# T-437: Review studio Origin enforcement (review tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-345
Independent check: none
Branch: t-437-review-t345
Worktree: E:/Projects/AgentFlow/worktrees/t-437-review-t345
Resume: none
Verifies: T-345 @ 549a9ed590cf1a4893b20807d291a8ac95ec1ff8

## Goal

Independently review T-345 artifact 549a9ed590cf1a4893b20807d291a8ac95ec1ff8: the Origin gate is minimal and
correct (loopback host + bound port check, refusal before endpoint dispatch, empty
Origin allowed per the stated assumption, malformed/"null" refused), GET/OPTIONS and
endpoint payloads are untouched, and the new tests are real discriminating checks.
Read the diff and code yourself.

## Read first

- `.agentsflower/tasks/T-345-studio-origin-enforcement.md` (contract under test, Result at 549a9ed590cf1a4893b20807d291a8ac95ec1ff8)
- `.agentsflower/tools/studio.py` (StudioHandler._origin_allowed, do_POST gate)
- `.agentsflower/tests/test_studio.py` (TestOriginEnforcement)

## Allowed files

- `.agentsflower/tasks/.runtime/T-437.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of 549a9ed590cf1a4893b20807d291a8ac95ec1ff8)

## Acceptance criteria

- R-01: [review] the gate runs before do_POST dispatch and only for POST; the origin comparison pins the bound port (a wrong-port loopback origin is refused)
- R-02: [review] absent/empty Origin passes, literal "null" and malformed origins are refused; GET/OPTIONS paths unchanged in the diff
- R-03: [review] no endpoint/payload/state changes beyond the gate; nothing T-346 owns (Host enforcement, CORS headers) was touched
- R-04: [review] the new tests execute real refusal and acceptance cases and would fail on pre-gate code; only the two Allowed files changed; suite clean at 549a9ed590cf1a4893b20807d291a8ac95ec1ff8

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (184 passed / 0 failed)
Criteria:
- R-01: pass - the gate is the first statement of do_POST (studio.py:4460-4466), before Content-Length read and dispatch, and exists only in do_POST; _origin_allowed returns `port == self.server.server_address[1]` (the bound port) after requiring hostname in {127.0.0.1, localhost, ::1}; test_post_other_loopback_port_refused (self.port + 1) gets a real 403. evidence: .agentsflower/tasks/.runtime/T-437.evidence/T-437.checks-test_studio.log
- R-02: pass - absent, empty or whitespace-only Origin returns True early; literal "null" parses to hostname None and is refused (real 403); malformed origins are refused (urlparse/.port ValueError caught, missing hostname fails the loopback list); do_GET/do_OPTIONS/send_json have no diff hunks, so GET/OPTIONS paths are byte-identical. evidence: .agentsflower/tasks/.runtime/T-437.evidence/T-437.pregate-discrimination.log
- R-03: pass - git show --stat on 2fd1e28: only .agentsflower/tools/studio.py (+22) and .agentsflower/tests/test_studio.py (+64/-2); the studio.py hunk adds _origin_allowed and the do_POST guard only - no endpoint, payload or state change; Access-Control-Allow-Origin "*" in send_json/do_OPTIONS unchanged and no Host-header logic was added (T-346 scope). evidence: .agentsflower/tasks/.runtime/T-437.evidence/T-437.checks-test_studio.log
- R-04: pass - disposable checkout of parent 2d6e27d + the new test_studio.py: 3 of 5 TestOriginEnforcement tests fail (foreign-Origin POST /api/project/create returned 200 and really installed .agentsflower; wrong-port and "null" got 404 not 403), the 2 acceptance tests pass as intended; commit touches only the two Allowed files; suite clean at 2fd1e28 (184 tests OK). evidence: .agentsflower/tasks/.runtime/T-437.evidence/T-437.pregate-discrimination.log
New defects (outside the task):
- none. Note, not new: send_json still answers refusals with Access-Control-Allow-Origin: * - unchanged and explicitly deferred to T-346 by T-345.
Cannot verify, needs:
- none
Proposed memory updates:
- none
