# T-284: Remote CI for concrete candidate (F24b)

Role: developer
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-483, T-467, T-468
Independent check: tester
Branch: t-284-remote-ci-candidate
Worktree: E:/Projects/AgentFlow/worktrees/t-284-remote-ci-candidate
Resume: none

## Goal

Prepare (and only after explicit human consent, trigger) remote CI for the concrete landed candidate: the workflow must run the real matrix on the exact ref requested; the Result distinguishes local evidence from remote results - no remote claim before a real run.

## Read first

- `.github/workflows/ci.yml` (current/needed matrix)
- `.agentsflower/docs/release-validation.md`
- local stage-gate evidence

## Allowed files

- `.github/workflows/`
- `.agentsflower/docs/`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] C-01: Workflow defines the real test matrix matching local suite scope.
- [ ] C-02: The exact push/ref needing consent is named explicitly; nothing is pushed without it.
- [ ] C-03: Result separates local-pass evidence from remote-run status verbatim.
- [ ] C-04: If remote was run: matrix result recorded; if not: consent request recorded verbatim.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: d6285089fb27e3a2475d084929a0cde62e519118 on t-284-remote-ci-candidate
Files:
- .agentsflower/docs/release-validation.md - added the F24b concrete-candidate record for landed merge `71e1dddbd4321b8c98273b4fc6b4ce361d6f0e28`, named the exact consent-bound push/ref, separated local evidence from the missing remote run, corrected the canonical origin URL, and clarified that manual dispatch can use only a ref already present on the remote.
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (972 ran / 0 failed / 7 skipped)
- `git diff --check` -> pass (clean)
Local-pass evidence (local only, not remote CI): Windows 10 / Python 3.13: T-483 acceptance verify #2 passed `python -m unittest discover -s .agentsflower/tests -p test_e2e_lifecycle.py`, `python -m unittest discover -s .agentsflower/tests` (967 tests, 0 failed, 6 skipped), and `git diff --check`; the integrated acceptance check passed the same commands against tree `797960cc867c309b64102d17c784dd2e41abecf5`, identical to the tree of landed merge `71e1dddbd4321b8c98273b4fc6b4ce361d6f0e28`. This task's 972-test pass above is also local-only evidence.
Remote-run status (remote CI): not run; no push, manual workflow dispatch, run id/URL, or matrix result exists from this task, and none is claimed.
Consent request verbatim: "May I push 71e1dddbd4321b8c98273b4fc6b4ce361d6f0e28 to origin as refs/heads/ci-candidate-71e1ddd so the push trigger runs the CI matrix on that exact commit?"
Criteria:
- C-01: pass - the workflow runs `python -m unittest discover -s .agentsflower/tests` on `ubuntu-latest`, `macos-latest`, and `windows-latest` crossed with Python `3.10`, `3.11`, `3.12`, with `fail-fast: false`, read-only permissions, package integration, and MCP integration matching the local suite scope; evidence: .github/workflows/ci.yml
- C-02: pass - the exact push needing consent is `git push origin 71e1dddbd4321b8c98273b4fc6b4ce361d6f0e28:refs/heads/ci-candidate-71e1ddd`; the target ref is `refs/heads/ci-candidate-71e1ddd` at exactly that commit, and no push or trigger was performed; evidence: .agentsflower/docs/release-validation.md
- C-03: pass - this Result separates the verbatim headings "Local-pass evidence (local only, not remote CI)" and "Remote-run status (remote CI)"; the candidate record carries the same separation; evidence: .agentsflower/docs/release-validation.md
- C-04: pass - remote CI was not run, so no matrix result is recorded or claimed; the consent request is recorded verbatim above and in the candidate record; evidence: .agentsflower/docs/release-validation.md
Found, not fixed:
- none
Proposed memory updates:
- none
