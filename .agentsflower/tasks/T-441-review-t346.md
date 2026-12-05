# T-441: Review studio Host+CORS enforcement (review tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-346
Independent check: none
Branch: t-441-review-t346
Worktree: E:/Projects/AgentFlow/worktrees/t-441-review-t346
Resume: none
Verifies: T-346 @ 9759bc4f7f84db9cdb9a42f9a08c81c2dde6dc92

## Goal

Independently review T-346 artifact 9759bc4f7f84db9cdb9a42f9a08c81c2dde6dc92 by checklist: (1) `git show 9759bc4f7f84db9cdb9a42f9a08c81c2dde6dc92` - the
studio.py hunks are only _refuse_untrusted_host, _cors_allow_origin and their call
sites; (2) confirm the host check is the first statement in do_GET, do_POST and
do_OPTIONS and pins loopback host + bound port; (3) confirm every
Access-Control-Allow-Origin emission goes through _cors_allow_origin and never `*`;
(4) confirm T-345's _origin_allowed gate is unchanged; (5) run the task's Checks in
a disposable checkout and record results.

## Read first

- `.agentsflower/tasks/T-346-studio-host-and-cors.md` (contract under test, Result at 9759bc4f7f84db9cdb9a42f9a08c81c2dde6dc92)
- `.agentsflower/tools/studio.py` (_refuse_untrusted_host, _cors_allow_origin, _origin_allowed)
- `.agentsflower/tests/test_studio.py` (TestHostEnforcement, TestCorsPolicy)

## Allowed files

- `.agentsflower/tasks/.runtime/T-441.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of 9759bc4f7f84db9cdb9a42f9a08c81c2dde6dc92)

## Acceptance criteria

- R-01: [review] _refuse_untrusted_host runs first in do_GET/do_POST/do_OPTIONS; the allowlist pins loopback hosts and the bound port; refusal precedes any dispatch
- R-02: [review] Access-Control-Allow-Origin is emitted only via _cors_allow_origin, echoes only http://127.0.0.1:<port> / http://localhost:<port>, never `*`; refusal responses and no-Origin requests get no ACAO or a correct one
- R-03: [review] T-345's _origin_allowed gate is unchanged and still enforced; endpoint/payload/state behavior otherwise untouched
- R-04: [review] the new tests are discriminating (would fail pre-gate); only the two Allowed files changed; suite clean at 9759bc4f7f84db9cdb9a42f9a08c81c2dde6dc92

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (195 passed / 0 failed) in the disposable checkout of 9759bc4f7f84db9cdb9a42f9a08c81c2dde6dc92; evidence .agentsflower/tasks/.runtime/T-441.evidence/T-441.check-test_studio.log
Criteria:
- R-01: pass - `_refuse_untrusted_host()` is the first statement of do_OPTIONS (studio.py:4243), do_GET (4254) and do_POST (4490), and these are the only `def do_*` handlers; allowlist is `127.0.0.1`/`localhost` bare or with the bound `server_address[1]` port, case-insensitive (4475-4487); refusal is a 403 JSON via send_json before any path parsing or endpoint dispatch; evidence .agentsflower/tasks/.runtime/T-441.evidence/T-441.commit-9759bc4.diff
- R-02: pass - only two `Access-Control-Allow-Origin` emissions exist (send_json 4236, do_OPTIONS 4248), both via `_cors_allow_origin()` (4468-4473) which echoes Origin only on exact `http://127.0.0.1:<bound port>`/`http://localhost:<bound port>` (lowercased compare), else omits the header; the two literal `*` emissions were removed and none remain; refusal/no-Origin responses emit no ACAO or a correctly-echoed one (verified live: `test_post_mutating_surface_never_star`, `test_response_without_origin_has_no_acao`); evidence .agentsflower/tasks/.runtime/T-441.evidence/T-441.commit-9759bc4.diff
- R-03: pass - `_origin_allowed` (4453-4466) appears in the diff only as unchanged context and is still called in do_POST at 4492 immediately after the host check; all other hunks are pure insertions of the two helpers and their call sites, no endpoint/payload/state code touched; TestOriginEnforcement stays green in the 195-test run; evidence .agentsflower/tasks/.runtime/T-441.evidence/T-441.commit-9759bc4.diff
- R-04: pass - `git show --stat 9759bc4` changes only `.agentsflower/tools/studio.py` (+35/-2) and `.agentsflower/tests/test_studio.py` (+122), the task's two Allowed files; the 11 new tests are discriminating: run verbatim against pre-gate `9759bc4^` in a disposable temp clone, 10 of 11 methods fail (16 subTest failures: foreign Host reached dispatch/mutation, `ACAO: *` emitted) while only the positive control `test_loopback_hosts_reach_dispatch` passes, as designed; suite clean at the verified SHA (195 OK); evidence .agentsflower/tasks/.runtime/T-441.evidence/T-441.pregate-new-tests.log
New defects (outside the task):
- none
Cannot verify, needs:
- none
Proposed memory updates:
- none
