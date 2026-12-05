# T-439: Re-review studio Origin + test hermeticity (review tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-345
Independent check: none
Branch: t-439-review-t345-att2
Worktree: E:/Projects/AgentFlow/worktrees/t-439-review-t345-att2
Resume: none
Verifies: T-345 @ 549a9ed590cf1a4893b20807d291a8ac95ec1ff8

## Goal

Independently review T-345 artifact 549a9ed590cf1a4893b20807d291a8ac95ec1ff8 by checklist: (1) `git show 549a9ed590cf1a4893b20807d291a8ac95ec1ff8` - the
studio.py hunks are only the do_POST Origin gate plus _origin_allowed and the
test_studio.py hunks are only TestOriginEnforcement + the StudioApiCase
machine-state isolation; (2) read _origin_allowed and confirm bound-port pinning
and empty-Origin pass / "null"-Origin refuse; (3) read StudioApiCase.setUp and
confirm the AGENTFLOW_MACHINE_STATE_DIR patch is per-test and restored;
(4) run the task's Checks verbatim in a disposable checkout and record results.

## Read first

- `.agentsflower/tasks/T-345-studio-origin-enforcement.md` (contract under test, Result at 549a9ed590cf1a4893b20807d291a8ac95ec1ff8)
- `.agentsflower/tools/studio.py` (StudioHandler._origin_allowed, do_POST gate)
- `.agentsflower/tests/test_studio.py` (TestOriginEnforcement, StudioApiCase)

## Allowed files

- `.agentsflower/tasks/.runtime/T-439.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of 549a9ed590cf1a4893b20807d291a8ac95ec1ff8)

## Acceptance criteria

- R-01: [review] the gate runs before do_POST dispatch only for POST; comparison pins the bound port
- R-02: [review] absent/empty Origin passes; "null"/malformed refused; GET/OPTIONS unchanged in the diff
- R-03: [review] the AGENTFLOW_MACHINE_STATE_DIR isolation in StudioApiCase.setUp is correctly scoped (per-test temp dir, restored after, covers all derived classes); nothing T-346 owns was touched
- R-04: [review] the new tests are discriminating (refusal cases fail on pre-gate code); only the two Allowed files changed; suite clean at 549a9ed590cf1a4893b20807d291a8ac95ec1ff8

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (184 passed / 0 failed in 93.8s, checkout at 549a9ed590cf1a4893b20807d291a8ac95ec1ff8; evidence: .agentsflower/tasks/.runtime/T-439.evidence/T-439.check1_test_studio.txt)
Criteria:
- R-01: pass - `_origin_allowed()` is the first statement of `do_POST` (studio.py:4461), before path parse/dispatch and before any mutation; its only call site is do_POST (no gate in do_GET/do_OPTIONS); refusal returns 403 + diagnosable `refused: Origin ...` JSON; `port == self.server.server_address[1]` pins the actual bound port (post-bind getsockname tuple, matches `server_address = ("127.0.0.1", actual_port)` at studio.py:4818). evidence: .agentsflower/tasks/.runtime/T-439.evidence/T-439.code_review_notes.txt
- R-02: pass - absent/empty Origin -> `if not origin: return True` (curl/local workflow unchanged); `Origin: null` -> urlparse hostname None -> refused 403 (tested, was 404 pre-gate); malformed port -> `parsed.port` ValueError -> refused; the studio.py diff adds only `_origin_allowed` + the do_POST gate - no do_GET/do_OPTIONS lines changed. evidence: .agentsflower/tasks/.runtime/T-439.evidence/T-439.code_review_notes.txt, .agentsflower/tasks/.runtime/T-439.evidence/T-439.commit_549a9ed.diff
- R-03: pass - `StudioApiCase.setUp` creates a per-test `tempfile.TemporaryDirectory` + `patch.dict(os.environ, {"AGENTFLOW_MACHINE_STATE_DIR": tmp})`, `addCleanup(self._machine_env.stop)` restores it after each test (LIFO: env restored before dir cleanup); all 5 subclass setUp overrides call `super().setUp()`, other classes inherit; `machine_capacity.state_dir()` reads the env at call time so the patch is effective; nothing T-346 owns (Host-header policy, do_OPTIONS CORS headers) appears in the diff. evidence: .agentsflower/tasks/.runtime/T-439.evidence/T-439.code_review_notes.txt
- R-04: pass - new tests are discriminating: on 549a9ed^ + the new test file, all 3 refusal tests FAIL (foreign-Origin POST /api/project/create returned 200 and ran install.py - a real mutation; loopback-other-port and "null" got 404 != 403) while both acceptance tests pass; only the two Allowed files changed (.agentsflower/tasks/.runtime/T-439.evidence/T-439.diff_scope_and_whitespace.txt; `git diff --check` clean); suite clean at 549a9ed: scoped 184 OK, full `python -m unittest discover -s .agentsflower/tests` 917 tests OK (skipped=6, 508s; evidence: .agentsflower/tasks/.runtime/T-439.evidence/T-439.check2_full_suite.txt). evidence: .agentsflower/tasks/.runtime/T-439.evidence/T-439.pregate_test_studio_origin.txt
New defects (outside the task):
- none found. Informational only: GET /api/capacity?refresh=1 still forces a probe re-measurement (a non-POST side effect outside this leaf's POST scope); a `localhost.` trailing-dot Origin is refused - strict allowlist, fails safe.
Cannot verify, needs:
- nothing
Proposed memory updates:
- none
