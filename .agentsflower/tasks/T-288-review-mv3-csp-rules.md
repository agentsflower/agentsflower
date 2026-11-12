# T-288: Review MV3 CSP rules (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Verifies: T-271 @ 6dceb9728d967984c3a5f2166360e133d5eb936d
Independent check: none - independent reviewer

## Goal

Independent code review of T-271's artifact at the exact SHA
`6dceb9728d967984c3a5f2166360e133d5eb936d` in a fresh detached checkout.
This is REVIEW, not functional testing: read the diff closely and judge
scope fidelity, regression coverage quality, and hidden behavior.
Report findings; do not modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - every changed file is inside the task's
  Allowed list (mv3_lint.py + its tests); nothing else changed.
- [ ] R-02: No weakened or deleted tests; new regression tests genuinely
  exercise the linter end-to-end (subprocess/real invocations, not
  tautologies).
- [ ] R-03: Token logic is exact-match (not substring) for banned
  tokens; the remote-source rule applies only to the script-governing
  directive; no over-broad matching introduced.
- [ ] R-04: No hidden behavior: no unrelated edits, no debug leftovers,
  no secrets, no commented-out logic, no network/destructive calls added.
- [ ] R-05: Edge cases sane: empty CSP, missing script-src (default-src
  fallback), MV2/manifest absence, case sensitivity.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_mv3_lint.py"`
- `git diff --check`

## Result

Outcome: completed
Verdict: partial
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_mv3_lint.py"` -> pass (11 passed / 0 failed)
- `git diff --check` -> pass (clean on worktree and on commit range 6dceb97^..6dceb97)
Criteria:
- R-01: pass - `git diff --name-only 6dceb97^ 6dceb97` lists only
  .agentsflower/skills/chrome-extension-mv3/scripts/mv3_lint.py and
  .agentsflower/tests/test_mv3_lint.py; both inside T-271 Allowed files.
- R-02: pass - test_mv3_lint.py is a new file, so nothing was deleted or
  weakened; all 11 tests spawn the real linter via subprocess on a temp
  manifest and assert exit code plus JSON findings, not tautologies.
  evidence: .agentsflower/tests/test_mv3_lint.py
- R-03: pass - banned tokens matched by exact token after quote-strip
  ('wasm-unsafe-eval' passes; 'unsafe-eval'/'unsafe-inline' fail, including
  upper-case forms); remote-source rule fires only on script-src with
  default-src fallback; https/wss on connect-src/img-src/media-src produce no
  error. Matching was narrowed, not broadened; see R-05 for the under-coverage
  that narrowing creates.
  evidence: .agentsflower/tasks/.runtime/T-288.evidence/probe_mv3_csp.out.txt
- R-04: pass - small logic swap plus one explanatory comment; no debug
  leftovers, secrets, commented-out logic, network or destructive calls;
  worktree clean (`git status --porcelain` empty).
- R-05: partial - the enumerated edge cases are all sane (empty CSP yields no
  error, same as before; missing script-src falls back to default-src, verified
  both refusing and overridden; MV2 string form and absent CSP still refused;
  directive and token matching is case-insensitive). However probes confirm
  remote-code bypasses the previous substring scan did catch:
  "script-src-elem https://evil.example.com", "script-src-attr 'unsafe-inline'"
  and "worker-src https://..." each return MV3_COMPLIANT exit=0, though per
  CSP3 these directives govern script execution. Disclosed by the developer
  in T-271 "Found, not fixed".
  evidence: .agentsflower/tasks/.runtime/T-288.evidence/probe_mv3_csp.out.txt
  evidence: .agentsflower/tasks/.runtime/T-288.evidence/probe_mv3_csp.py
New defects (outside the task):
- references/manifest-v3-rules.md still lists "WASM `unsafe-eval`" among
  remote-code bans; the doc now disagrees with the linter it documents.
- script-src-elem/script-src-attr/worker-src sit outside the checked
  directive set, so remote code or unsafe-inline there is silently accepted;
  a regression vs the pre-change substring scan (disclosed in T-271 Result).
Cannot verify, needs:
- none
Proposed memory updates:
- known-issues: mv3_lint CSP check resolves only script-src -> default-src;
  script-src-elem/attr and worker-src bypass the remote-code and banned-token
  rules (confirmed by T-288 review of 6dceb97).
