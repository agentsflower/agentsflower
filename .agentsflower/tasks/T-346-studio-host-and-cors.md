# T-346: Studio Host enforcement + CORS tightening (F15a, decomposed)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-345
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
Outcome: completed
Change: 9759bc4f7f84db9cdb9a42f9a08c81c2dde6dc92 on t-346-studio-host-cors
Files:
- .agentsflower/tools/studio.py - added `_refuse_untrusted_host()` (single Host allowlist: `127.0.0.1`/`localhost`, bare or with the bound port, case-insensitive; 403+JSON otherwise) called first from do_GET/do_POST/do_OPTIONS; added `_cors_allow_origin()` echoing Origin only for `http://127.0.0.1:<port>`/`http://localhost:<port>`; `send_json`/`do_OPTIONS` emit `Access-Control-Allow-Origin` only via that helper, never `*`
- .agentsflower/tests/test_studio.py - added `StudioApiCase.raw()` returning response headers; new `TestHostEnforcement` (5 tests) and `TestCorsPolicy` (6 tests)
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (195 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> pass (928 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- O-04: pass - foreign Host (`evil.example`, `rebind.attacker.tld`, `127.0.0.1.evil.com`, wrong bound port) refused 403 before dispatch on GET/POST/OPTIONS; mutating POST leaves no `.agentsflower` behind: evidence .agentsflower/tests/test_studio.py (TestHostEnforcement), .agentsflower/tools/studio.py (`_refuse_untrusted_host`)
- O-05: pass - no response or preflight emits `Access-Control-Allow-Origin: *`; ACAO echoes only `http://127.0.0.1:<port>`/`http://localhost:<port>` and is omitted for absent/foreign/wrong-port Origin: evidence .agentsflower/tests/test_studio.py (TestCorsPolicy), .agentsflower/tools/studio.py (`_cors_allow_origin`, `send_json`, `do_OPTIONS`)
- O-06: pass - Origin-less POST/GET requests and the Studio's own loopback Origin still reach dispatch (404 `Unknown API endpoint` / 200); T-345's `_origin_allowed` refusal untouched, its 5 TestOriginEnforcement tests still green in the 195-test run: evidence .agentsflower/tests/test_studio.py
- O-07: pass - 11 new nonzero regression cases execute under TestHostEnforcement/TestCorsPolicy in the checked suite run: evidence .agentsflower/tests/test_studio.py
Found, not fixed:
- none
Proposed memory updates:
- none
