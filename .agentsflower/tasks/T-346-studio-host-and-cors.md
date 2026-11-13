# T-346: Studio Host enforcement + CORS tightening (F15a, decomposed)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-345, T-265
Independent check: tester
Branch: t-346-studio-host-cors
Worktree: E:/Projects/AgentFlow/worktrees/t-346-studio-host-cors
Resume: none

## Goal

Leaf of T-265 (Jev Hard 1.77 -> decomposed: T-345 + T-346).
`StudioHandler` advertises `Access-Control-Allow-Origin: *` and ignores
the Host header (studio.py ~lines 3838-3847), leaving the loopback API
reachable via DNS rebinding and cross-origin reads.

Pinned mechanism (follow exactly):
- Add ONE Host check in a single shared dispatch point (e.g. a small
  `_refuse_untrusted_host()` called first from do_GET/do_POST/
  do_OPTIONS - not duplicated per endpoint).
- Allowed Host values: `127.0.0.1`, `localhost`, optionally with the
  bound port (`127.0.0.1:<port>`, `localhost:<port>`). Compare case-
  insensitively; refuse everything else with 403 + JSON error before
  any handler logic runs.
- CORS: in `send_json` and `do_OPTIONS`, replace the literal `*` with
  an echo of the request Origin ONLY when it is
  `http://127.0.0.1:<port>` or `http://localhost:<port>` (the Studio's
  own origin); omit Access-Control-Allow-Origin otherwise.

This leaf: (a) Host-header policy - a request whose Host is not the
loopback bind (127.0.0.1/localhost on the actual bound port) is refused
before the handler runs, so a rebound name cannot reach the API;
(b) CORS headers - never advertise `*` on the mutating surface;
preflight/response headers echo only the allowed loopback origin.
The same-origin UI and non-browser local clients (no Origin) keep
working - do not break the existing local workflow, and preserve
T-345's Origin refusal.

## Read first

- `.agentsflower/tools/studio.py` StudioHandler: CORS headers
  (~3838-3847), do_OPTIONS/do_GET/do_POST dispatch, T-345's Origin check
- `.agentsflower/tests/test_studio.py` for handler fixtures

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- The Origin refusal logic itself (T-345); endpoint semantics/payloads
  for allowed requests; the 127.0.0.1 bind; frontend files; other
  tools; state files.

## Acceptance criteria

- [ ] O-04: A request with a non-loopback Host header -> refused (DNS
  rebinding surface closed), before any mutation.
- [ ] O-05: CORS headers never advertise `*` on the mutating surface;
  preflight echoes only the allowed loopback origin.
- [ ] O-06: Same-origin UI and Origin-less local clients keep working;
  T-345's foreign-Origin refusal still holds.
- [ ] O-07: Regression coverage executes nonzero cases for O-04..O-06.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
