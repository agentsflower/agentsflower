# T-284: Remote CI for concrete candidate (F24b)

Role: developer
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-466, T-467, T-468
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
