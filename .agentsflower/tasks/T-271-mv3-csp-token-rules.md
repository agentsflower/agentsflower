# T-271: MV3 CSP token rules (F18a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-271-mv3-csp-token-rules
Worktree: E:/Projects/AgentFlow/worktrees/t-271-mv3-csp-token-rules
Resume: none

## Goal

Repair the CSP validation in the chrome-extension-mv3 linter so it enforces
Chrome's actual Manifest V3 rules by token, not by substring. Today
`_check_csp_string` flags any `unsafe-eval`/`unsafe-inline` substring and any
`https?://` occurrence: a manifest using the permitted `wasm-unsafe-eval`
source is wrongly refused (it contains the substring `unsafe-eval`), and a
manifest with `connect-src https://api.example.com` is wrongly refused even
though MV3 bans remotely hosted CODE, not remote network endpoints.

Per Chrome's MV3 rules: `wasm-unsafe-eval` is a distinct, permitted source
keyword; `unsafe-eval`/`unsafe-inline` remain banned for extension pages;
`script-src` (or its absence defaulting to `self`) is the directive that
must not allow remote code; `connect-src`, `img-src`, `media-src` etc. may
carry `https:` sources. Distinguish directives and tokens; keep refusing MV2
string-form CSP and missing `content_security_policy` as today.

## Read first

- `.agentsflower/skills/chrome-extension-mv3/scripts/mv3_lint.py`
- `.agentsflower/skills/chrome-extension-mv3/manifest-v3-rules.md`
- `.agentsflower/skills/chrome-extension-mv3/SKILL.md`

## Allowed files

- `.agentsflower/skills/chrome-extension-mv3/scripts/mv3_lint.py`
- `.agentsflower/skills/chrome-extension-mv3/manifest-v3-rules.md`
- `.agentsflower/tests/test_mv3_lint.py`

## Do not touch

- Other skills, tools, state files, remotes, pushes, deployment.
- Do not weaken existing MV2/CSP refusals to make new cases pass.

## Acceptance criteria

- [ ] F-01: `wasm-unsafe-eval` inside `extension_pages` (or sandbox) CSP is
  NOT flagged as a banned `unsafe-eval`; `unsafe-eval`/`unsafe-inline`
  tokens themselves still produce an error.
- [ ] F-02: `connect-src` (and other non-script directives) carrying
  `https:`/`wss:` sources do not produce a remote-code error; a `script-src`
  (or default-src fallback permitting scripts) carrying a remote/https
  source still produces the remote-code error.
- [ ] F-03: Directive-scoped parsing: a banned token inside `connect-src`
  does not trigger a script ban finding; verdicts keep errors vs warnings
  semantics and exit codes (0 compliant, 1 non-compliant/invalid).
- [ ] F-04: New regression coverage in `test_mv3_lint.py` executes nonzero
  cases for each criterion above (positive allowed, positive refused).

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_mv3_lint.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
