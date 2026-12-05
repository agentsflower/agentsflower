# T-430: Verify concurrent Studio server (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-343
Independent check: none
Branch: t-430-verify-t343-functional
Worktree: E:/Projects/AgentFlow/worktrees/t-430-verify-t343-functional
Resume: none
Verifies: T-343 @ e61dbd02ba463c341d48e1c53a474accc42e1abe

## Goal

Independently verify T-343 artifact e61dbd02ba463c341d48e1c53a474accc42e1abe: the Studio server now handles requests concurrently (a deliberately slow in-flight request does not block an unrelated GET) while bind address, port, URLs, dispatch and shutdown semantics are unchanged. Build your own concurrent-request check against a real running server in a checkout of e61dbd02ba463c341d48e1c53a474accc42e1abe - do not just re-run the developer tests.

## Read first

- `.agentsflower/tasks/T-343-studio-concurrent-server.md` (contract under test, Result at e61dbd02ba463c341d48e1c53a474accc42e1abe)
- `.agentsflower/tools/studio.py` (run_studio, StudioHandler)
- `.agentsflower/tests/test_studio.py` (TestConcurrentServer)

## Allowed files

- `.agentsflower/tasks/.runtime/T-430.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of e61dbd02ba463c341d48e1c53a474accc42e1abe)

## Acceptance criteria

- V-01: [functional] your own fixture: while a slow endpoint is in-flight on the real server, an unrelated GET responds promptly (time-bound assertion), and responds correctly (not queued-then-stale)
- V-02: [functional] no per-request data bleed: the concurrent second response carries its own correct content
- V-03: [functional] single-request behavior, bind, URLs and shutdown unchanged - sequential requests still work; the server still closes on shutdown (daemon threads, no hang)
- V-04: [functional] suite passes at e61dbd02ba463c341d48e1c53a474accc42e1abe; record pass/fail counts

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (172 passed / 0 failed) - clean detached worktree at the exact Verifies SHA e61dbd02ba463c341d48e1c53a474accc42e1abe; evidence: .agentsflower/tasks/.runtime/T-430.evidence/T-430.check1_unittest.txt
- `python -m unittest discover -s .agentsflower/tests` -> pass (905 passed / 0 failed, 6 skipped) - supplementary full-suite run at the same SHA, matches the developer's count; evidence: .agentsflower/tasks/.runtime/T-430.evidence/T-430.check2_fullsuite.txt
Criteria:
- V-01: pass - own fixture (T-430.concurrency_probe.py) boots the real studio.run_studio() on a real ephemeral port in the e61dbd02 checkout; a real production endpoint (/api/projects) is held in-flight by an event-gated find_projects wrapper. While blocked (confirmed via slow_entered), GET / answered in 0.060s (<3s bound) with HTTP 200 and the real index.html (39437 bytes, topnav/kanban-grid markers), and the slow request was still in-flight after the fast response (not queued-then-stale). Negative control (T-430.negative_control.py): the identical probe with studio.ThreadingHTTPServer forced to http.server.HTTPServer stalls the same GET into a urlopen TimeoutError, so the check discriminates the pre-T-343 behavior. evidence: .agentsflower/tasks/.runtime/T-430.evidence/T-430.concurrency_probe.py .agentsflower/tasks/.runtime/T-430.evidence/T-430.concurrency_probe.out.txt .agentsflower/tasks/.runtime/T-430.evidence/T-430.negative_control.py .agentsflower/tasks/.runtime/T-430.evidence/T-430.negative_control.out.txt
- V-02: pass - while the slow request stayed in-flight, a second concurrent GET /api/status returned 200 with its own correct JSON (ok, version, has_framework, has_graft, project, project_path); the released slow request then returned its own distinct payload {"ok": true, "projects": [...]}. No shared or stale per-request data crossed between the two responses. evidence: .agentsflower/tasks/.runtime/T-430.evidence/T-430.concurrency_probe.out.txt
- V-03: pass - sequential GETs / and /studio.js both returned 200 non-empty (39437 and 148428 bytes); the captured server bound to ('127.0.0.1', <port>) via the unchanged find_free_port path; httpd.daemon_threads is True; with a second request deliberately still blocked, shutdown()+server_close() returned in 0.508s (no join-hang), the run_studio thread exited, and the orphaned request thread terminated after release. Pre-existing note (already disclosed by the developer, unchanged by the diff): server_close() runs only on the KeyboardInterrupt path; a normally-returning serve_forever leaves the socket unclosed. evidence: .agentsflower/tasks/.runtime/T-430.evidence/T-430.concurrency_probe.out.txt
- V-04: pass - at e61dbd02ba463c341d48e1c53a474accc42e1abe: test_studio.py 172 passed / 0 failed; full discover 905 passed / 0 failed / 6 skipped. evidence: .agentsflower/tasks/.runtime/T-430.evidence/T-430.check1_unittest.txt .agentsflower/tasks/.runtime/T-430.evidence/T-430.check2_fullsuite.txt
New defects (outside the task):
- none observed in the artifact; the disclosed pre-existing server_close gap noted under V-03 is unchanged behavior, not a T-343 regression.
Cannot verify, needs:
- none
Proposed memory updates:
- none
