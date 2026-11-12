# T-304: Verify mv3 CSP token rules (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-271 @ 16eed0cfdf0c8180cc46072ffe3b598c38cb9818
Independent check: none - independent verifier

## Goal

Independently verify T-271's artifact at the exact SHA `16eed0cfdf0c8180cc46072ffe3b598c38cb9818` in a fresh
detached checkout and session. T-271 fixed `_check_csp_string` in mv3_lint.py: banned tokens must match exactly (wasm-unsafe-eval allowed), directive scope respected, and the CSP3 fallback chain (script-src-elem/-attr, worker-src -> script-src -> default-src) governs scripts.

Procedure, fixed: (1) read the changed code and its caller surface at
this SHA; (2) drive the changed behavior with real inputs proving the
fixed semantics; (3) check error/edge paths are unchanged; (4) run the
Checks; (5) mutation check - temporarily break the fix and confirm the
new tests fail, restore, confirm green; (6) pre-fix baseline - drive the
same inputs on the parent commit and show the defect reproduced there;
(7) exercise the real caller chain end-to-end, not only unit seams.

## Acceptance criteria

- [ ] V-01: wasm-unsafe-eval inside extension_pages/sandbox CSP is NOT
  flagged; literal unsafe-eval and unsafe-inline tokens still error.
- [ ] V-02: connect-src and other non-script directives carrying https/wss
  sources produce no remote-code error; script-src (or default-src
  fallback) carrying remote/https sources still errors.
- [ ] V-03: A banned token inside connect-src does not trigger a script
  ban finding; exit codes preserved (0 compliant, 1 non-compliant).
- [ ] V-04: script-src-elem, script-src-attr and worker-src resolve via
  the CSP3 fallback chain - banned tokens or remote sources placed only
  there are still refused (no bypass vs the old substring scan).
- [ ] V-05: manifest-v3-rules.md matches the linter: wasm-unsafe-eval
  permitted, not listed as remote-code banned.
- [ ] V-90: Mutation check - temporarily break the fix and confirm the
  new tests fail; restore and confirm green.
- [ ] V-91: Pre-fix baseline - the same inputs on the parent commit
  reproduce the original defect; show before/after evidence.
- [ ] V-92: `git diff --check` clean; the known environmental
  test_git_init_dry_run_creates_nothing failure is not a defect of this
  artifact (documented: temp fixtures sit inside the user-profile git
  work tree on this host, fails identically on the unmodified base).
- [ ] V-93: Caller chain - drive the change through its real entry
  point/caller end-to-end and confirm the fixed semantics reach the
  caller's observable output.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_mv3_lint.py"`
- `git diff --check`

## Result
