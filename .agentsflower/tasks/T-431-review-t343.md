# T-431: Review concurrent Studio server (review tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-343
Independent check: none
Branch: t-431-review-t343
Worktree: E:/Projects/AgentFlow/worktrees/t-431-review-t343
Resume: none
Verifies: T-343 @ e61dbd02ba463c341d48e1c53a474accc42e1abe

## Goal

Independently review T-343 artifact e61dbd02ba463c341d48e1c53a474accc42e1abe: the change is a true concurrent server switch (ThreadingHTTPServer, daemon threads) with zero behavioral drift in bind/port/URLs/dispatch/shutdown; no shared-state locking was smuggled in (T-344 scope); the concurrent test is a real discriminating check. Read the diff and code yourself.

## Read first

- `.agentsflower/tasks/T-343-studio-concurrent-server.md` (contract under test, Result at e61dbd02ba463c341d48e1c53a474accc42e1abe)
- `.agentsflower/tools/studio.py` (run_studio, StudioHandler)
- `.agentsflower/tests/test_studio.py` (TestConcurrentServer)

## Allowed files

- `.agentsflower/tasks/.runtime/T-431.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of e61dbd02ba463c341d48e1c53a474accc42e1abe)

## Acceptance criteria

- R-01: [review] run_studio change is minimal and correct: ThreadingHTTPServer instantiated identically to the old HTTPServer call, daemon_threads set, nothing else in bind/port/dispatch/shutdown touched
- R-02: [review] no handler-level shared-state locking added (T-344 scope respected); per-request state still per-request
- R-03: [review] the concurrent-request test is discriminating (would fail on the old single-threaded server) and the sequential guard is real
- R-04: [review] no unrelated changes beyond Allowed files; suite clean at e61dbd02ba463c341d48e1c53a474accc42e1abe

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (172 passed / 0 failed) at e61dbd0; also ran full suite `python -m unittest discover -s .agentsflower/tests` -> OK (905 tests, 6 skipped, 0 failed); `git diff --check e61dbd0^ e61dbd0` clean; evidence: .agentsflower/tasks/.runtime/T-431.evidence/T-431.check-test_studio.txt, .agentsflower/tasks/.runtime/T-431.evidence/T-431.check-full-suite.txt
Criteria:
- R-01: pass - diff of e61dbd0 on studio.py is exactly 3 lines: import swap `HTTPServer` -> `ThreadingHTTPServer` (line 29), `httpd = ThreadingHTTPServer(server_address, StudioHandler)` (line 4751) with identical args, and `httpd.daemon_threads = True` (line 4752). `server_address`, `find_free_port`, URL/banner prints, `auto_open` Timer, `serve_forever`, and the KeyboardInterrupt/`server_close()` path are byte-identical to the parent. `daemon_threads = True` also preserves old shutdown semantics: socketserver._Threads.append skips daemon threads, so `server_close()` never blocks on in-flight requests (verified against Python 3.13.7 stdlib source)
- R-02: pass - the commit adds no Lock/Semaphore/acquire anywhere; the only lock in studio.py (`_capacity_probe_lock`, line 2696) already exists in parent 330dd85 (T-338). No handler code touched at all - the only studio.py hunks are the import and run_studio; per-request state handling is unchanged
- R-03: pass - TestConcurrentServer is discriminating: `test_slow_request_does_not_block_another_get` blocks `/__slow__` inside the handler on `cls.slow_release` and requires GET `/` to return 200 in <3s while `result` still has no `status` key (proving the slow request is genuinely in-flight, not queued-then-served; it also returns the correct body `{"ok": True, "which": "slow"}` after release). On a single-threaded server the second urlopen can never be dispatched and fails via timeout=5. `test_run_studio_binds_threading_server` closes the other direction by patching `studio.ThreadingHTTPServer` and asserting run_studio constructs it with `("127.0.0.1", port)` and `StudioHandler`, calls serve_forever and server_close - a revert to HTTPServer leaves `built` empty and fails. Sequential guard `test_sequential_requests_still_work` does real GETs of `/` and `/studio.js` asserting 200 + non-empty body
- R-04: pass - `git diff --name-only e61dbd0^ e61dbd0` lists exactly the two Allowed files (.agentsflower/tools/studio.py +5/-2, .agentsflower/tests/test_studio.py +96); nothing else. Suite clean at e61dbd0 per the check outputs above
New defects (outside the task):
- none found
Cannot verify, needs:
- nothing blocking; two minor test-strength notes (not defects): the `daemon_threads` assertion in test_run_studio_binds_threading_server would also pass via the ThreadingHTTPServer class default even without the explicit instance assignment, and TestConcurrentServer never calls httpd.shutdown()/server_close() - harmless since the serve thread is a daemon
Proposed memory updates:
- none
