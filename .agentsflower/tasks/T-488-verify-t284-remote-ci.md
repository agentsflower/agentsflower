# T-488: Verify remote CI candidate preparation (functional tester)

Role: tester
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-284
Independent check: none - independent verifier
Verifies: T-284 @ d6285089fb27e3a2475d084929a0cde62e519118

## Goal

Independently verify T-284's remote-CI candidate preparation artifact at exact SHA
`d6285089fb27e3a2475d084929a0cde62e519118` in the disposable checkout. The artifact is documentation-only; the workflow it
validates is pre-existing. Prove mechanically that the workflow really defines the claimed
matrix, that the candidate record names the exact consent-bound push/ref, that local and
remote evidence are separated verbatim, and that no remote run/push/matrix result is claimed.

The artifact commit intentionally does not carry the T-284 Result. Read the current
main Task File `E:/Projects/AgentFlow/code/.agentsflower/tasks/T-284-remote-ci-candidate.md`
for the claims under test; the copy in the artifact checkout is contract text only.

Fixed procedure: inspect the exact commit and its diff read-only; parse/read
`.github/workflows/ci.yml` and `.agentsflower/docs/release-validation.md`; validate the
candidate merge SHA `71e1dddbd4321b8c98273b4fc6b4ce361d6f0e28` with git plumbing in the
artifact history; run the contract checks; preserve command output, environment facts and a
concise mechanical validation under `.agentsflower/tasks/.runtime/T-488.evidence/` with
`T-488.*` names. Do not contact or mutate the remote. In Result evidence lines, cite only
`T-488.*` evidence paths and do not use bare score-like tokens after `evidence:`.

## Read first

- `.agentsflower/tasks/T-284-remote-ci-candidate.md` (contract under test; Result is in the main folder)
- `.github/workflows/ci.yml` (pre-existing workflow under validation)
- `.agentsflower/docs/release-validation.md` (artifact under test)

## Allowed files

- `.agentsflower/tasks/.runtime/T-488.evidence/` (evidence output only; name files `T-488.*`)

## Do not touch

- Git refs, worktrees, branches, product/source files, Task Files other than this task's own Result, state files, ledger rows, remotes, pushes, workflow dispatch, deployment. Validation is read-only except for `T-488.evidence` and this task's Result.

## Acceptance criteria

- [ ] V-01: [functional] the exact commit is inspectable; its parent is exactly `683f408e859a4ff15998c35dc57848a60d3199dc`; its incremental diff changes only `.agentsflower/docs/release-validation.md`; no workflow, product, test, state, runtime, remote or deployment change hides in the artifact.
- [ ] V-02: [functional] `.github/workflows/ci.yml` in the exact-SHA checkout mechanically matches the claimed scope: push/pull_request/workflow_dispatch triggers, read-only contents permission, tests on ubuntu/macos/windows x Python 3.10/3.11/3.12 with `fail-fast: false`, the exact unittest command, plus package and MCP integration jobs consistent with the local suite scope.
- [ ] V-03: [functional] the candidate record names the exact push `git push origin 71e1dddbd4321b8c98273b4fc6b4ce361d6f0e28:refs/heads/ci-candidate-71e1ddd`; the candidate SHA exists as the claimed landed merge in artifact history, and the target ref is explicitly consent-bound.
- [ ] V-04: [functional] local-pass evidence and remote-run status appear as separate verbatim headings/content in both the Result and candidate record; the remote status is honestly `not run`, with no run id/URL/matrix result or remote CI pass claimed.
- [ ] V-05: [functional] the full-suite and diff-hygiene claims are reproducible or honestly bounded in the exact-SHA checkout, and all supporting command output plus environment facts are preserved under `T-488.evidence`.

## Checks

- `python -m unittest discover -s .agentsflower/tests` - V-05
- `git diff --check` - V-01, V-05

## Result
