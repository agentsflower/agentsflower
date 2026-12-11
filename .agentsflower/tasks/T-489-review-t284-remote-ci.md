# T-489: Review remote CI candidate preparation (review tester)

Role: tester
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-284
Independent check: none - independent reviewer
Verifies: T-284 @ d6285089fb27e3a2475d084929a0cde62e519118

## Goal

Review-only verification of T-284's remote-CI candidate preparation artifact at exact SHA
`d6285089fb27e3a2475d084929a0cde62e519118` in the disposable checkout. Assess narrowness, workflow/matrix accuracy,
consent-boundary clarity, evidence provenance honesty and the accuracy of the Result's
claims by checklist. Do not modify the checked artifact or product state, and do not push,
dispatch or contact the remote.

The artifact commit intentionally does not carry the T-284 Result. Read the current
main Task File `E:/Projects/AgentFlow/code/.agentsflower/tasks/T-284-remote-ci-candidate.md`
for the claims under test; the copy in the artifact checkout is contract text only.
Report `fail` only for a concrete contradiction you can cite, or `partial` with the
specific gap. Preserve review notes and any command output under
`.agentsflower/tasks/.runtime/T-489.evidence/` with `T-489.*` names. In Result evidence
lines, cite only `T-489.*` evidence paths and do not use bare score-like tokens after
`evidence:`.

## Read first

- `.agentsflower/tasks/T-284-remote-ci-candidate.md` (contract under test; Result is in the main folder)
- `.github/workflows/ci.yml` (pre-existing workflow under review)
- `.agentsflower/docs/release-validation.md` (artifact under review)
- `.agentsflower/docs/project-rules.md` and root `AGENTS.md` (no-push/source-authority boundary)

## Allowed files

- `.agentsflower/tasks/.runtime/T-489.evidence/` (evidence output only; name files `T-489.*`)

## Do not touch

- Git refs, worktrees, branches, product/source files, Task Files other than this task's own Result, state files, ledger rows, remotes, pushes, workflow dispatch, deployment. Review is read-only except for `T-489.evidence` and this task's Result.

## Acceptance criteria

- [ ] R-01: [review] the exact commit is inspectable and narrowly scoped: only `.agentsflower/docs/release-validation.md` changed; no hidden workflow, product, test, state, runtime, remote or deployment side effect exists.
- [ ] R-02: [review] the workflow really matches the claimed local suite scope and matrix; any mismatch in operating systems, Python versions, triggers, permissions, package integration or MCP integration is identified rather than papered over.
- [ ] R-03: [review] the exact consent-bound push/ref is clear, minimal and actionable for a human; the artifact neither performs nor implies authorization for a push, manual dispatch, deployment or external-project rollout.
- [ ] R-04: [review] local versus remote evidence provenance is semantically honest: local green is never represented as remote CI, the old failing remote run/macOS gap is not hidden, and the missing new remote matrix is explicit.
- [ ] R-05: [review] the Result's claims, candidate SHA/tree reasoning, checks and verbatim consent request are accurate and supported; any limitation in proving the negative "nothing was pushed" is stated rather than overstated.

## Checks

- `python -m unittest discover -s .agentsflower/tests` - R-05
- `git diff --check` - R-01, R-05

## Result
