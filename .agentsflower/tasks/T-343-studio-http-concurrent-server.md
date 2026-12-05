# T-343: Studio HTTP concurrent server switch (F14a, decomposed)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-337
Independent check: tester
Branch: t-343-studio-concurrent-server
Worktree: E:/Projects/AgentFlow/worktrees/t-343-studio-concurrent-server
Resume: none

## Goal

Leaf of T-263 (Jev Hard 1.80 -> decomposed: T-343 + T-344). `run_studio`
serves the UI on a single-threaded `HTTPServer` (studio.py ~line 4398):
one slow request blocks every other request.

This leaf, concretely: `run_studio` currently instantiates
`http.server.HTTPServer` at studio.py:4751. Switch it to
`http.server.ThreadingHTTPServer` (stdlib, same constructor signature:
`ThreadingHTTPServer(server_address, StudioHandler)`) with
`daemon_threads = True` so request threads die with the server and
`serve_forever`/`shutdown` semantics stay unchanged. Bind address,
port handling, URLs, handler dispatch and shutdown must be untouched.
Per-request state stays per-request; do NOT add shared-state locks
here - the read-consistency audit and minimal synchronization belongs
to T-344. A small trivial guard for an obvious server
bootstrap/shutdown race is in scope only if the switch itself needs
one; handler-level state locking is not.

## Read first

- `.agentsflower/tools/studio.py` `run_studio` (~4398), server shutdown
  path, existing threading use (~2502, 2864)
- `.agentsflower/tests/test_studio.py` for server fixtures

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Handler endpoints, payloads, response content; shared-state locking
  inside handlers (T-344); frontend files; other tools; state files.

## Acceptance criteria

- [ ] C-01: While a deliberately slow endpoint is in-flight, an
  unrelated GET still responds promptly - demonstrated with a real
  concurrent-request check.
- [ ] C-02: A second request's response is correct, not queued-then-
  stale, nor corrupted by the in-flight request's per-request data.
- [ ] C-03: Single-request behavior, URLs, endpoints, bind and shutdown
  unchanged (regression guard).
- [ ] C-04: Regression coverage executes a nonzero concurrent-request
  case plus a sequential-behavior guard.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: e61dbd02ba463c341d48e1c53a474accc42e1abe on t-343-studio-concurrent-server
Files:
- .agentsflower/tools/studio.py - `run_studio` now instantiates `ThreadingHTTPServer` and sets `httpd.daemon_threads = True`; import line updated (`HTTPServer` became unused). Bind address, port probing, URLs, handler dispatch, `serve_forever`/`shutdown`/`server_close` semantics untouched.
- .agentsflower/tests/test_studio.py - new `TestConcurrentServer(StudioApiCase)` (+ `import time`): real concurrent-request check against `studio.ThreadingHTTPServer` + `StudioHandler` with a blocking `/__slow__` endpoint, a sequential-behavior guard, and a `run_studio` construction/shutdown binding test.
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (172 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> pass (905 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass (no output)
Criteria:
- C-01: pass - `test_slow_request_does_not_block_another_get` in .agentsflower/tests/test_studio.py: while `/__slow__` is blocked inside the real handler (event confirmed via `slow_entered`), a GET `/` completes in <3s with HTTP 200 while the slow request is still in-flight. Ad-hoc repro on the previous `HTTPServer` showed the same second GET timing out, proving the test discriminates.
- C-02: pass - same test: the second response is the real `index.html` body (asserts "AgentsFlower Studio" marker), `result` still empty proves the fast answer was not queued-then-stale, and the released slow request returns its own correct JSON `{"ok": True, "which": "slow"}` - no per-request data bleed.
- C-03: pass - `test_run_studio_binds_threading_server` verifies `run_studio` builds `("127.0.0.1", port)` with `StudioHandler`, calls `serve_forever`, closes via `server_close` on the KeyboardInterrupt path, and `daemon_threads` is True; the full pre-existing 172-test studio suite passes unchanged.
- C-04: pass - nonzero concurrent case `test_slow_request_does_not_block_another_get` plus sequential guard `test_sequential_requests_still_work` (two consecutive GETs `/`, `/studio.js` -> 200, non-empty) in .agentsflower/tests/test_studio.py.
Found, not fixed:
- Pre-existing: `run_studio` only calls `server_close()` inside the `except KeyboardInterrupt` branch; a `serve_forever` that returns normally leaves the socket unclosed. Unchanged by this task.
- Handler-level shared-state locking is intentionally absent per the task split; the read-consistency audit belongs to T-344, which should note `run_studio` now serves concurrent handler threads as of this commit.
Proposed memory updates:
- For T-344's scope note: Studio serves on `ThreadingHTTPServer` (daemon request threads) since e61dbd0 on t-343-studio-concurrent-server; `test_studio.TestConcurrentServer` is the concurrent-server regression anchor.
