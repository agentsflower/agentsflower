# T-271: MV3 CSP token rules (F18a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-271-mv3-csp-token-rules
Worktree: E:/Projects/AgentFlow/worktrees/t-271-mv3-csp-token-rules
Resume: 6dceb9728d967984c3a5f2166360e133d5eb936d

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

Attempt 2 scope extension (review R-05 findings): the script-governing
directive set is wider than script-src/default-src - per CSP3,
`script-src-elem` and `script-src-attr` fall back to script-src then
default-src, and `worker-src` falls back to script-src then default-src;
remote code or `unsafe-inline`/`unsafe-eval` placed only there must NOT
bypass the checks (the old substring scan caught them). Resolve the
effective CSP3 fallback chain per script directive kind and apply the
same banned-token and remote-source rules. Also fix the stale rule line
in `references/manifest-v3-rules.md` that still lists WASM `unsafe-eval`
among remote-code bans - it now disagrees with the linter it documents.

## Read first

- `.agentsflower/skills/chrome-extension-mv3/scripts/mv3_lint.py`
- `.agentsflower/skills/chrome-extension-mv3/manifest-v3-rules.md`
- `.agentsflower/skills/chrome-extension-mv3/SKILL.md`

## Allowed files

- `.agentsflower/skills/chrome-extension-mv3/scripts/mv3_lint.py`
- `.agentsflower/skills/chrome-extension-mv3/references/manifest-v3-rules.md`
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
- [ ] F-05: `script-src-elem`, `script-src-attr` and `worker-src` resolve
  through the CSP3 fallback chain (elem/attr/worker-src -> script-src ->
  default-src): banned tokens and remote sources placed only there are
  still refused - no bypass vs the pre-change scan.
- [ ] F-06: `references/manifest-v3-rules.md` no longer lists WASM
  `unsafe-eval` as remote-code-banned where the linter permits
  `wasm-unsafe-eval`; the documented rules match the linter.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_mv3_lint.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: 6dceb9728d967984c3a5f2166360e133d5eb936d on t-271-mv3-csp-token-rules
Files:
- .agentsflower/skills/chrome-extension-mv3/scripts/mv3_lint.py - _check_csp_string now
  parses the policy into directive -> source-token map and checks only the effective
  script directive (script-src, else default-src): 'unsafe-eval'/'unsafe-inline'
  flagged by exact token (so 'wasm-unsafe-eval' passes), and any unquoted
  scheme/host source flagged as remote code; https/wss on other directives allowed.
- .agentsflower/tests/test_mv3_lint.py - new: 11 CSP token/directive regression
  tests driving the linter via subprocess (exit code + JSON findings).
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_mv3_lint.py"` -> pass (11 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> fail (710 passed / 1 failed / 6 skipped)
  - sole failure: test_install.py test_git_init_dry_run_creates_nothing; pre-existing
    environment defect (this host's %TEMP% sits inside the C:\Users\Win10Pro git
    repo, so the dry-run folder resolves a parent HEAD and no 'git commit' action is
    planned). Failed identically in the pre-change baseline run (699+1 failure, same
    test, same assertion). Unrelated to this task's files.
- `git diff --check` -> pass
Criteria:
- F-01: pass - exact-token match; wasm-unsafe-eval allowed in extension_pages and
  sandbox CSP; unsafe-eval/unsafe-inline still error.
  evidence: .agentsflower/tests/test_mv3_lint.py .agentsflower/skills/chrome-extension-mv3/scripts/mv3_lint.py
- F-02: pass - remote/https sources in connect-src/img-src/media-src produce no
  error; remote source in script-src, or in default-src when it is the script
  fallback (no script-src), still errors.
  evidence: .agentsflower/tests/test_mv3_lint.py
- F-03: pass - banned token inside connect-src triggers no finding; error/warning
  severities and exit codes 0/1 unchanged; MV2 string CSP and missing CSP still
  refused.
  evidence: .agentsflower/tests/test_mv3_lint.py .agentsflower/skills/chrome-extension-mv3/scripts/mv3_lint.py
- F-04: pass - 11 new tests, each refused case asserts nonzero exit plus error
  findings, each allowed case asserts exit 0 with zero CSP errors.
  evidence: .agentsflower/tests/test_mv3_lint.py
Found, not fixed:
- Task contract names .agentsflower/skills/chrome-extension-mv3/manifest-v3-rules.md
  but the file lives at references/manifest-v3-rules.md; it still lists "WASM
  unsafe-eval" under remote-code bans. Editing it was outside the declared Allowed
  files path.
- script-src-elem/script-src-attr are not resolved as script directives (CSP
  fallback chain implemented: script-src -> default-src only); a remote source
  placed only there would not be flagged.
- test_install.test_git_init_dry_run_creates_nothing is environment-fragile on any
  host whose temp dir sits inside a parent git repo (see Checks); a fix would
  scope the rev-parse probe or the test, outside Allowed files here.
Proposed memory updates:
- known-issues: test_git_init_dry_run_creates_nothing fails deterministically when
  %TEMP% is inside a git worktree (this host: C:\Users\Win10Pro is a repo);
  install.py plans the initial commit on `git rev-parse --verify HEAD` failing,
  which a parent repo defeats.
