# T-305: Review mv3 CSP token rules (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-271 @ 16eed0cfdf0c8180cc46072ffe3b598c38cb9818
Independent check: none - independent reviewer

## Goal

Independent code review of T-271's artifact at the exact SHA `16eed0cfdf0c8180cc46072ffe3b598c38cb9818` in a
fresh detached checkout. This is REVIEW, not functional testing: read the
diff closely and judge scope fidelity, regression coverage quality, and
hidden behavior. Report findings; do not modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - every changed file is inside the task's
  Allowed list; nothing else changed.
- [ ] R-02: No weakened or deleted tests; new coverage asserts real
  behavior (not just shapes) for each acceptance criterion.
- [ ] R-03: The mechanism is correct for the stated defect - verified
  against the code/spec, not assumed; adjacent paths preserved.
- [ ] R-04: Error handling and classification preserved: failure shapes
  identical to before the change.
- [ ] R-05: No hidden behavior: no unrelated edits, no debug leftovers,
  no commented-out logic, no new network/destructive calls.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_mv3_lint.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_mv3_lint.py"` -> pass (Ran 17 tests, OK)
- `git diff --check` -> pass (exit 0; working tree clean, detached at 16eed0cf)
Criteria:
- R-01: pass - `git show --numstat 16eed0cf` lists exactly the three Allowed files
  (mv3_lint.py +29/-7, references/manifest-v3-rules.md +4/-2,
  test_mv3_lint.py +170/-0 new file); nothing else changed; worktree clean.
  evidence: .agentsflower/skills/chrome-extension-mv3/scripts/mv3_lint.py
  .agentsflower/skills/chrome-extension-mv3/references/manifest-v3-rules.md
  .agentsflower/tests/test_mv3_lint.py
- R-02: pass - test_mv3_lint.py is a new file (no test deleted or weakened);
  17 subprocess tests assert real behavior: exit code, verdict string and
  finding messages per criterion (allowed+refused for F-01 tokens, F-02
  remote/non-script, F-03 directive scope+exit codes, F-05 elem/attr/worker
  fallback, F-06 covered by the doc diff itself).
  evidence: .agentsflower/tests/test_mv3_lint.py
- R-03: pass - directive map parses name->lowercased sources; each
  script-governing directive resolves via the first present name in its
  contract chain (elem/attr/worker-src -> script-src -> default-src), matching
  CSP3 replace-not-merge semantics; exact-token match for 'unsafe-eval'/
  'unsafe-inline' (wasm-unsafe-eval passes); every unquoted source in a
  resolved script list is refused as remote (covers https:, wss:, data:, *,
  bare hosts). Manual probes: `script-src 'self' https://unsafe-eval.example.com`
  still refused (NON_COMPLIANT); `default-src 'unsafe-inline'; script-src 'self'`
  now passes - correct directive-scoped semantics, not a bypass (all script
  directives resolve to 'self'; unsafe-inline there only reaches style
  contexts). Adjacent paths preserved: missing CSP error, MV2 string refusal +
  re-lint, sandbox section lint, info finding, exit codes all unchanged in
  callers (mv3_lint.py:127-144).
- R-04: pass - identical failure shapes: same `add("error",
  "content_security_policy", where, ...)` classification and 0/1 exit codes;
  messages now name the effective directive (e.g. "CSP script-src allows
  remote script sources") and remote findings dedupe per (directive, source),
  so finding counts may differ from the old once-per-policy scan - severity,
  rule field and verdict semantics identical.
- R-05: pass - no unrelated edits, no debug leftovers, no commented-out logic,
  no new network or destructive calls; linter change is self-contained, tests
  use local subprocess only; manifest-v3-rules.md edit removes exactly the
  stale WASM ban line and documents wasm-unsafe-eval as permitted.
New defects (outside the task):
- none found. Known residual (already disclosed in T-271's Result): the
  real CSP3 worker-src chain also traverses child-src, so a banned token or
  remote source placed only in `child-src` is not refused (probe:
  `script-src 'self'; child-src https://evil.example` -> MV3_COMPLIANT). The
  contract's chain omitted child-src deliberately; child-src is deprecated.
Cannot verify, needs:
- none
Proposed memory updates:
- none (T-271 already proposed the test_install %TEMP%-in-git-repo known issue)
