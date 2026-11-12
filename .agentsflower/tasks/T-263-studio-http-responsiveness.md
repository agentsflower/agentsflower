# T-263: Studio HTTP responsiveness (F14a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-263-studio-http-responsiveness
Worktree: E:/Projects/AgentFlow/worktrees/t-263-studio-http-responsiveness
Resume: none

## Goal

`run_studio` serves the UI on a single-threaded `HTTPServer` (studio.py
~line 4398). One long-running request - a chat call, a Graft analysis, a
dashboard build - holds the server and blocks EVERY other request: page
navigation, GET status, static assets. The UI freezes during any slow
endpoint.

Serve requests concurrently (e.g. `ThreadingHTTPServer`) so a slow POST
never blocks an unrelated GET. Concurrent serving must not corrupt
shared state: reads stay consistent and any shared mutable state used by
handlers gets the minimal synchronization needed (do NOT serialize all
writes here - F14b's dedicated task T-264 handles write atomicity; this
task only makes the server concurrent and keeps reads safe). Keep the
bind address, port handling, URLs and handler behavior unchanged.

## Read first

- `.agentsflower/tools/studio.py` `run_studio` (~4398), StudioHandler's
  shared-state usage, existing threading use (~2502, 2864)
- `.agentsflower/tests/test_studio.py` for server fixtures

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Handler endpoints, payloads, or response content; frontend files;
  write-serialization policy beyond read safety (that is T-264's scope);
  state files, remotes.

## Acceptance criteria

- [ ] H-01: While a deliberately slow endpoint is in-flight, an unrelated
  GET (status or static asset) still responds promptly - demonstrated
  with a concurrent-request check, not just code reading.
- [ ] H-02: A second request's response is correct, not queued-then-stale.
- [ ] H-03: No torn reads introduced: a GET observing shared state during
  a concurrent request never sees a half-updated object (minimal
  synchronization on the read path).
- [ ] H-04: Single-request behavior, URLs, endpoints and shutdown
  unchanged (regression guard).
- [ ] H-05: Regression coverage executes nonzero cases for H-01..H-03.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
