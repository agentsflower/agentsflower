# T-440: Verify studio Host+CORS enforcement (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-346
Independent check: none
Branch: t-440-verify-t346-functional
Worktree: E:/Projects/AgentFlow/worktrees/t-440-verify-t346-functional
Resume: none
Verifies: T-346 @ 9759bc4f7f84db9cdb9a42f9a08c81c2dde6dc92

## Goal

Independently verify T-346 artifact 9759bc4f7f84db9cdb9a42f9a08c81c2dde6dc92 on a real running Studio server
(checkout 9759bc4f7f84db9cdb9a42f9a08c81c2dde6dc92, ephemeral port): Host-header enforcement refuses foreign hosts on
GET/POST/OPTIONS before any dispatch or side effect, and CORS headers echo only
the Studio loopback origin (never `*`) while absent-Origin and Origin-less tools
keep working. Drive real HTTP requests with crafted Host and Origin headers -
do not just re-run the developer tests.

## Read first

- `.agentsflower/tasks/T-346-studio-host-and-cors.md` (contract under test, Result at 9759bc4f7f84db9cdb9a42f9a08c81c2dde6dc92)
- `.agentsflower/tools/studio.py` (_refuse_untrusted_host, _cors_allow_origin, _origin_allowed)
- `.agentsflower/tests/test_studio.py` (TestHostEnforcement, TestCorsPolicy)

## Allowed files

- `.agentsflower/tasks/.runtime/T-440.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of 9759bc4f7f84db9cdb9a42f9a08c81c2dde6dc92)

## Acceptance criteria

- V-01: [functional] real server: foreign Host (evil domain, host-spoof like 127.0.0.1.evil.com, loopback on wrong port) -> 403 on GET, POST and OPTIONS; a mutating POST leaves no side effect
- V-02: [functional] correct Host (127.0.0.1 / localhost with bound port, bare or explicit) reaches dispatch on all methods
- V-03: [functional] no response emits Access-Control-Allow-Origin: *; ACAO echoes only the loopback origin with bound port and is omitted for absent/foreign origins; preflight (OPTIONS) same rules
- V-04: [functional] suite passes at 9759bc4f7f84db9cdb9a42f9a08c81c2dde6dc92; record pass/fail counts

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (195 passed / 0 failed, 106.5s, at 9759bc4f7f84db9cdb9a42f9a08c81c2dde6dc92) - evidence: .agentsflower/tasks/.runtime/T-440.evidence/T-440.check-test_studio.txt
Criteria:
- V-01: pass - independent live run of `python .agentsflower/tools/studio.py --port 8931` in the detached checkout of 9759bc4 (real socket requests via http.client, not the dev tests): GET/POST/OPTIONS with foreign Host (evil.example, rebind.attacker.tld, host-spoof 127.0.0.1.evil.com, wrong-port 127.0.0.1:8932 + localhost:8932, empty-port 127.0.0.1:, evil.example:8931, [::1]:8931, and a request with no Host header at all) all -> 403 JSON `refused: Host ... is not the Studio's loopback bind` before dispatch; mutating POST /api/project/create Host=evil.example -> 403 and the canary target/.agentsflower was never created; POST /api/project/attach Host=127.0.0.1.evil.com -> 403 and attached_projects.json byte-identical before/after; control POST /api/project/create with the correct Host -> 200 (endpoint is live and mutating when reached) - evidence: .agentsflower/tasks/.runtime/T-440.evidence/T-440.live-functional.txt .agentsflower/tasks/.runtime/T-440.evidence/T-440.server-log.txt
- V-02: pass - Host 127.0.0.1:8931, localhost:8931, bare 127.0.0.1, bare localhost, LOCALHOST:8931 and LocalHost:8931 all -> 200 ok:true on GET /api/status (real dispatch, version 2.18.2, project_path = this checkout); GET / -> 200 text/html UI; OPTIONS -> 204; POST unknown endpoint -> 404 `Unknown API endpoint`; POST /api/project/attach with a bad dir -> 400 (dispatch reached, no mutation) - evidence: .agentsflower/tasks/.runtime/T-440.evidence/T-440.live-functional.txt
- V-03: pass - across all 51 probed live responses zero emitted Access-Control-Allow-Origin `*`; ACAO echoes exactly http://127.0.0.1:8931 / http://localhost:8931 only for those two Origins on GET, POST and the 204 OPTIONS preflight; ACAO omitted for absent Origin and for foreign (https://evil.example), wrong-port (http://127.0.0.1:8932), `null`, https-scheme loopback, trailing-slash and subdomain-spoof (evil127.0.0.1, 127.0.0.1.evil.com) Origins; POST mutating surface follows the same rules and T-345's foreign-Origin POST refusal still returns 403 before dispatch; static GET / emits no ACAO at all - evidence: .agentsflower/tasks/.runtime/T-440.evidence/T-440.live-functional.txt
- V-04: pass - verbatim suite at the Verifies SHA: Ran 195 tests in 106.533s, OK (195 passed / 0 failed) - evidence: .agentsflower/tasks/.runtime/T-440.evidence/T-440.check-test_studio.txt
New defects (outside the task):
- none observed
Cannot verify, needs:
- nothing unverified; transparency note: the first probe driver exited on a tester-side unpacking bug after the preflight block (traceback visible mid-transcript); all per-probe verdict lines were recorded and the remaining POST-CORS probes ran in the appended second part, 51 pass / 0 fail total
Proposed memory updates:
- none
