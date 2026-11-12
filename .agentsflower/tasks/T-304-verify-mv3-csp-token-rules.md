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
Outcome: completed
Verdict: pass
Scope: detached HEAD at 16eed0cfdf0c8180cc46072ffe3b598c38cb9818 (== Verifies), clean tree,
AGENTFLOW_TARGET=local; evidence folder .agentsflower/tasks/.runtime/T-304.evidence/
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_mv3_lint.py"` -> pass (17 passed / 0 failed)
- `git diff --check` -> pass (exit 0; `git diff --check HEAD^ HEAD` on the artifact also clean)
Criteria:
- V-01: pass - 'wasm-unsafe-eval' in extension_pages and in sandbox CSP -> exit 0, MV3_COMPLIANT, zero CSP errors; literal 'unsafe-eval' and 'unsafe-inline' tokens -> exit 1 with "CSP script-src contains unsafe-eval/unsafe-inline; banned in MV3".
  evidence: .agentsflower/tasks/.runtime/T-304.evidence/functional-v01-v04.txt (cases v01a-v01d)
- V-02: pass - connect-src https+wss, img-src/media-src https: -> exit 0, no CSP findings; script-src https://cdn.example.com -> "CSP script-src allows remote script sources" error, exit 1; default-src remote source without script-src -> same error on default-src (fallback governs scripts).
  evidence: .agentsflower/tasks/.runtime/T-304.evidence/functional-v01-v04.txt (cases v02a-v02c)
- V-03: pass - connect-src 'unsafe-eval' -> exit 0, zero findings (no script ban triggered); exit codes preserved across all 14 fixture cases (0 compliant, 1 non-compliant); MV2 string CSP and missing content_security_policy still refused, exit 1.
  evidence: .agentsflower/tasks/.runtime/T-304.evidence/functional-v01-v04.txt (v03, edge-mv2-string-csp, edge-missing-csp)
- V-04: pass - remote source only in script-src-elem -> refused; 'unsafe-eval' only in script-src-attr -> refused; remote source and 'unsafe-inline' only in worker-src -> refused; explicit 'self' on elem/worker directives overrides a remote default-src and stays clean, so the elem/attr/worker-src -> script-src -> default-src resolution works both ways (no bypass vs the old substring scan).
  evidence: .agentsflower/tasks/.runtime/T-304.evidence/functional-v01-v04.txt (v04a-v04d), check1-scoped-tests.txt
- V-05: pass - references/manifest-v3-rules.md removed "WASM unsafe-eval" from the remote-code ban list and documents wasm-unsafe-eval as a distinct permitted token; the rules table still lists unsafe-eval/unsafe-inline/http(s) script sources as flagged, matching the linter.
  evidence: .agentsflower/tasks/.runtime/T-304.evidence/v05-doc-check.txt
- V-90: pass - mutation check: changed the exact-token test to substring matching (`"unsafe-eval" in token or "unsafe-inline" in token`) -> exactly the 3 wasm-unsafe-eval tests fail (14 passed / 3 failed, "CSP ... contains wasm-unsafe-eval; banned in MV3"); restored via git checkout -> 17/17 green, `git status --porcelain` empty.
  evidence: .agentsflower/tasks/.runtime/T-304.evidence/v90-mutation-fail.txt, v90-mutation-restored-green.txt
- V-91: pass - pre-fix baseline: parent's mv3_lint.py (HEAD^ = 6dad174e9122e677016048b772c226bdee1d150a, extracted via `git show`, HEAD not moved) on the same fixtures reproduces the original defect: wasm fixture exit 1 ("CSP contains unsafe-eval"), connect-src https exit 1 ("allows remote script/connect sources"), connect-src 'unsafe-eval' exit 1; refused cases (script-src remote, unsafe-eval, elem remote) are refused on both versions - before/after demonstrated.
  evidence: .agentsflower/tasks/.runtime/T-304.evidence/v91-prefix-baseline.txt
- V-92: pass - `git diff --check` exit 0; full suite `python -m unittest discover -s .agentsflower/tests`: 717 run, sole failure test_install.test_git_init_dry_run_creates_nothing (6 skipped) - the documented environmental failure (%TEMP% sits inside the C:\Users\Win10Pro git worktree); install.py and test_install.py are untouched by this artifact (`git diff HEAD^ HEAD` on both is empty), so it fails identically on the unmodified base and is not a defect of this change.
  evidence: .agentsflower/tasks/.runtime/T-304.evidence/check-full-suite.txt, check2-git-diff-check.txt
- V-93: pass - real caller chain end-to-end: `python mv3_lint.py <dir>` (main -> lint_manifest -> _check_csp_string -> _report) in default text mode prints "Verdict: MV3_COMPLIANT" exit 0 for the wasm and connect-src-https fixtures and "Verdict: NON_COMPLIANT" + "[E] CSP script-src allows remote script sources" exit 1 for the remote script-src fixture - fixed semantics reach the caller's observable output, not only the unittest seam.
  evidence: .agentsflower/tasks/.runtime/T-304.evidence/v93-caller-chain.txt
New defects (outside the task):
- Observation, contract-consistent: directive scoping now means non-script directives outside the governed set never flag remote sources (e.g. `object-src https://x` or `frame-src https://x` alone pass unflagged, where the old substring scan flagged any https?:// anywhere; frame-src's real CSP3 chain via child-src is not implemented). Within T-271's contract scope; flagged for Orchestrator awareness only.
Cannot verify, needs:
- none
Proposed memory updates:
- known-issues: independently confirmed - test_install.test_git_init_dry_run_creates_nothing fails deterministically on this host (sole failure in a 717-test run) because %TEMP% resolves inside the C:\Users\Win10Pro git worktree; unrelated to changed files.
