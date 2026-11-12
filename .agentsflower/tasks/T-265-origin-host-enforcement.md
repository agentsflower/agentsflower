# T-265: Origin/Host enforcement (F15a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-265-origin-host-enforcement
Worktree: E:/Projects/AgentFlow/worktrees/t-265-origin-host-enforcement
Resume: none

## Goal

StudioHandler answers with `Access-Control-Allow-Origin: *` and accepts
POSTs with no Origin/Host validation (studio.py ~lines 3838-3847). The
local API is bound to 127.0.0.1 but any website the user visits can POST
to it (drive-by CSRF / DNS-rebinding class): mutating endpoints are
reachable cross-origin with no check.

Enforce origin/host policy: requests carrying an Origin that is not the
Studio's own loopback origin (or absent where a browser form/fetch would
send one) are refused BEFORE the handler mutates anything; CORS
preflight/response headers must echo only the allowed origin, never `*`
for the mutating surface; Host header should be limited to the loopback
bind (127.0.0.1/localhost on the actual port) so rebinding to another
name cannot reach the API. The normal same-origin UI must keep working
unchanged (GET/POST from the Studio page itself, direct curl/local
clients without an Origin header stay functional per the existing local
workflow - do not break non-browser local use).

## Read first

- `.agentsflower/tools/studio.py` StudioHandler: the CORS headers
  (~3838-3847), do_GET/do_POST/do_OPTIONS dispatch, how Origin/Host
  headers are currently (not) checked
- `.agentsflower/tests/test_studio.py` for handler fixtures

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Endpoint semantics/payloads for allowed requests; the 127.0.0.1 bind;
  frontend files; other tools; state files, remotes.

## Acceptance criteria

- [ ] O-01: A POST with a foreign Origin -> refused before any mutation,
  with a diagnosable refusal status/message.
- [ ] O-02: A POST/GET from the Studio's own origin and requests without
  an Origin header work exactly as before (normal UI unaffected).
- [ ] O-03: CORS headers never advertise `*` on the mutating surface;
  preflight echoes only the allowed loopback origin.
- [ ] O-04: A request with a non-loopback Host header -> refused (DNS
  rebinding surface closed).
- [ ] O-05: Regression coverage executes nonzero cases for O-01..O-04.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
