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
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (final verbatim rerun: 972 ran / 0 failures or errors / 7 skipped; initial verbatim run: 972 ran / 1 ambient WinError 10053 error / 7 skipped, and the isolated failing test passed)
- `git diff --check` -> pass (clean; the artifact-range diff check is also clean)
Criteria:
- V-01: pass - exact commit d6285089fb27e3a2475d084929a0cde62e519118 is inspectable at the detached checkout HEAD; its parent is exactly 683f408e859a4ff15998c35dc57848a60d3199dc; the incremental diff changes only `.agentsflower/docs/release-validation.md` (38 insertions, 3 deletions), so no workflow, product, test, state, runtime, remote, or deployment file change is hidden in the artifact evidence: .agentsflower/tasks/.runtime/T-488.evidence/T-488.commit-inspection.txt .agentsflower/tasks/.runtime/T-488.evidence/T-488.diff-full.txt .agentsflower/tasks/.runtime/T-488.evidence/T-488.artifact-diff-check.txt .agentsflower/tasks/.runtime/T-488.evidence/T-488.mechanical-validation-summary.txt
- V-02: pass - mechanical validation confirms the exact push/pull_request/workflow_dispatch trigger block, read-only contents permission, credential-nonpersistent checkouts, exactly the tests/package/mcp jobs, the ubuntu/macos/windows x Python 3.10/3.11/3.12 fail-fast-false test matrix, the exact unittest command, and package plus MCP integration commands/scopes consistent with their explicit local integration scripts evidence: .agentsflower/tasks/.runtime/T-488.evidence/T-488.workflow-validation.txt .agentsflower/tasks/.runtime/T-488.evidence/T-488.integration-scope-validation.txt .agentsflower/tasks/.runtime/T-488.evidence/T-488.matrix-count-validation.txt .agentsflower/tasks/.runtime/T-488.evidence/T-488.mechanical-validation-summary.txt
- V-03: pass - the candidate record names the exact push `git push origin 71e1dddbd4321b8c98273b4fc6b4ce361d6f0e28:refs/heads/ci-candidate-71e1ddd` and explicitly consent-binds that target ref; git plumbing shows the candidate as a two-parent merge commit with the claimed subject and tree, present on the first-parent history of the exact artifact evidence: .agentsflower/tasks/.runtime/T-488.evidence/T-488.candidate-sha-validation.txt .agentsflower/tasks/.runtime/T-488.evidence/T-488.candidate-first-parent.txt .agentsflower/tasks/.runtime/T-488.evidence/T-488.claim-separation-validation.txt .agentsflower/tasks/.runtime/T-488.evidence/T-488.mechanical-validation-summary.txt
- V-04: pass - reading "verbatim" as explicit literal labeled entries in each artifact rather than byte-identical labels across artifacts, the main T-284 Result and the candidate record each separate local-pass evidence from remote status; both remote statuses say not run, the exact consent request matches verbatim, and no candidate run id/URL, positive matrix result, or remote CI pass is claimed evidence: .agentsflower/tasks/.runtime/T-488.evidence/T-488.claim-separation-validation.txt .agentsflower/tasks/.runtime/T-488.evidence/T-488.artifact-contract-boundary.txt .agentsflower/tasks/.runtime/T-488.evidence/T-488.mechanical-validation-summary.txt
- V-05: pass - full-suite reproducibility is established transparently: the first verbatim run hit the already documented ambient Windows Studio WinError 10053 socket flake once, the isolated failing test passed, and the final verbatim full-suite rerun passed 972 tests with 7 skipped; final worktree and artifact-range diff hygiene are clean, and command output plus environment facts are preserved evidence: .agentsflower/tasks/.runtime/T-488.evidence/T-488.contract-check-summary.txt .agentsflower/tasks/.runtime/T-488.evidence/T-488.environment.txt .agentsflower/tasks/.runtime/T-488.evidence/T-488.flake-context.txt .agentsflower/tasks/.runtime/T-488.evidence/T-488.check-unittest.txt .agentsflower/tasks/.runtime/T-488.evidence/T-488.check-unittest-rerun.txt .agentsflower/tasks/.runtime/T-488.evidence/T-488.isolated-studio-rerun.txt .agentsflower/tasks/.runtime/T-488.evidence/T-488.check-git-diff-check.txt .agentsflower/tasks/.runtime/T-488.evidence/T-488.final-worktree-status.txt
New defects (outside the task):
- none observed; the WinError 10053 full-suite interruption is the already documented Windows Studio environment-flake class, not a new product defect
Cannot verify, needs:
- none
Proposed memory updates:
- none
