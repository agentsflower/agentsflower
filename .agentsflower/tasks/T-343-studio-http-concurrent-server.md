# T-343: Studio HTTP concurrent server switch (F14a, decomposed)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-337, T-263
Independent check: tester
Branch: t-343-studio-concurrent-server
Worktree: E:/Projects/AgentFlow/worktrees/t-343-studio-concurrent-server
Resume: none

## Goal

Leaf of T-263 (Jev Hard 1.80 -> decomposed: T-343 + T-344). `run_studio`
serves the UI on a single-threaded `HTTPServer` (studio.py ~line 4398):
one slow request blocks every other request.

This leaf: switch the server to concurrent request handling (e.g.
`ThreadingHTTPServer` or the existing threading pattern used elsewhere
in this codebase) while keeping the bind address, port handling, URLs,
handler dispatch and shutdown semantics unchanged. Per-request state
must stay per-request; do NOT add shared-state locks here - the
read-consistency audit and minimal synchronization belongs to T-344,
which lands after this leaf. If the switch itself requires a small
trivial guard to avoid an obvious race on server bootstrap/shutdown,
that is in scope; handler-level state locking is not.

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
