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
