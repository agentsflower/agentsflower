# T-285: Verify MV3 CSP token rules (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Verifies: T-271 @ 6dceb9728d967984c3a5f2166360e133d5eb936d
Independent check: none - independent verifier

## Goal

Independently verify T-271's artifact at the exact SHA
`6dceb9728d967984c3a5f2166360e133d5eb936d` in a fresh detached checkout and
session. T-271 fixed `mv3_lint.py`'s `_check_csp_string` (F18a): exact
forbidden tokens `unsafe-eval`/`unsafe-inline` refused while
`wasm-unsafe-eval` is allowed; legitimate `connect-src` https/wss URLs
pass while remote code in the script-governing directive is refused.

Procedure, fixed: (1) find the linter's invocation in its SKILL.md or the
new test file; (2) build a minimal MV3 manifest fixture dir in the
checkout's temp area with a CSP of `script-src 'wasm-unsafe-eval'` and
confirm NO eval/inline finding; (3) same fixture with `'unsafe-eval'` then
`'unsafe-inline'` -> findings present; (4) fixture with `connect-src
https://api.example.com` alone -> no remote-code finding; (5) remote host
under `script-src`/`default-src` -> finding present; (6) run the Checks.
Judge by the linter's actual exit/findings output, not the diff.

## Acceptance criteria

- [ ] V-01: `wasm-unsafe-eval` in script-src produces NO eval/inline
  finding; `unsafe-eval` and `unsafe-inline` each produce the finding.
- [ ] V-02: `connect-src https://api.example.com` alone produces no
  remote-code finding; a remote host under script-src/default-src does.
- [ ] V-03: The checks apply to the effective script directive; other
  directives' remote URLs are not refused.
- [ ] V-04: `python -m unittest discover -s .agentsflower/tests -p
  "test_mv3_lint.py"` passes on this checkout.
- [ ] V-05: `git diff --check` clean; the known environmental
  test_install.py::test_git_init_dry_run_creates_nothing failure may be
  observed but is NOT a defect of this artifact.
- [ ] V-06: Mutation check - in the disposable checkout, temporarily
  weaken the fix (restore substring matching for the banned tokens) and
  confirm the new regression tests FAIL on it; restore and confirm
  green. Report which mutation each test caught.
- [ ] V-07: Edge probes - empty CSP, no script-src with default-src
  present, quoted vs unquoted host sources, case variants.
- [ ] V-08: Pre-fix baseline - in a second detached checkout at the
  artifact's parent commit, run the SAME fixtures (wasm-unsafe-eval,
  connect-src https): show the OLD linter mis-flagged them, then that
  the artifact passes them - before/after evidence, not just green.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_mv3_lint.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_mv3_lint.py"` -> pass (11 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> fail (704 passed / 1 failed / 6 skipped; sole failure is test_install.py::test_git_init_dry_run_creates_nothing, the environmental failure V-05 names as not a defect of this artifact)
- `git diff --check` -> pass (exit 0, clean; also clean for range 6dad174..6dceb97)
Criteria:
- V-01: pass - evidence: .agentsflower/tasks/.runtime/T-285.evidence/fixtures-artifact.json. F1 `script-src 'self' 'wasm-unsafe-eval'` and F1b sandbox variant -> exit 0, MV3_COMPLIANT, zero CSP errors; F2 `'unsafe-eval'` and F3 `'unsafe-inline'` -> exit 1 with "CSP contains unsafe-eval/unsafe-inline; banned in MV3".
- V-02: pass - evidence: fixtures-artifact.json. F4 `connect-src https://api.example.com` (with script-src 'self') and F4b connect-src alone -> exit 0, no remote-code finding; F5a remote host in script-src and F5b remote host in default-src (no script-src) -> exit 1 "CSP allows remote script sources; MV3 bans remotely hosted code".
- V-03: pass - evidence: fixtures-artifact.json. Checks apply to the effective script directive: F5c `default-src https://cdn.example.com; script-src 'self'` -> exit 0 (script-src overrides default-src); E7 `'unsafe-eval'` under connect-src -> exit 0; remote URLs on connect-src/img-src/media-src (F4, plus the unit test) are not refused.
- V-04: pass - evidence: .agentsflower/tasks/.runtime/T-285.evidence/check-test_mv3_lint.txt ("Ran 11 tests ... OK").
- V-05: pass - `git diff --check` exit 0. Full suite: 711 tests, exactly 1 failure = test_install.py::test_git_init_dry_run_creates_nothing (the named environmental failure), 6 skipped; evidence: check-full-suite.txt.
- V-06: pass - evidence: mutation-run.txt and post-restore-run.txt. Mutation applied by `git checkout 6dad174 -- .agentsflower/skills/chrome-extension-mv3/scripts/mv3_lint.py` (restores substring matching for banned tokens plus the blanket https?:// scan); 5 tests failed: test_wasm_unsafe_eval_in_extension_pages_is_allowed and test_wasm_unsafe_eval_in_sandbox_is_allowed (substring "unsafe-eval" inside the wasm token), test_banned_token_in_connect_src_does_not_trigger_script_ban (whole-policy substring match), test_remote_sources_on_non_script_directives_are_allowed and test_remote_default_src_overridden_by_script_src_is_allowed (blanket https?:// scan). Restored via `git checkout HEAD -- <file>`; 11/11 green, `git status --porcelain` empty.
- V-07: pass - evidence: fixtures-artifact.json. Empty CSP `{"extension_pages": ""}` -> exit 0, no findings (identical on pre-fix; see New defects). No script-src with default-src present -> default-src governs scripts (F5b refused). Case variants `SCRIPT-SRC 'UNSAFE-EVAL'` and `'Unsafe-Inline'` -> refused (lowercasing works). Quoted vs unquoted: unquoted `unsafe-eval` refused; unquoted `wasm-unsafe-eval` refused as a remote source (fail-closed); quoted `'https://cdn.example.com'` in script-src -> exit 0 (see New defects).
- V-08: pass - evidence: fixtures-prefix.json, produced by running fixture_harness.py against a second detached checkout at parent 6dad174 (clone in OS temp). OLD linter mis-flagged: F1/F1b wasm-unsafe-eval -> NON_COMPLIANT "CSP contains unsafe-eval"; F4/F4b connect-src https -> NON_COMPLIANT "CSP allows remote script/connect sources"; also F5c and E7 false-positives. Artifact passes all of them (fixtures-artifact.json). Harness: fixture_harness.py.
New defects (outside the task):
- mv3_lint accepts `{"extension_pages": ""}` (empty CSP value) with zero findings; identical behavior on the pre-fix linter, so not a regression - candidate hardening task.
- A quoted host source `'https://cdn.example.com'` inside script-src is not refused (leading quote makes it keyword-like to the check). The pre-fix blanket https?:// scan did flag it, so this is a small fail-open edge introduced by the fix; practical impact is low because browsers ignore that invalid source expression - candidate hardening task.
Cannot verify, needs:
- none
Proposed memory updates:
- none
