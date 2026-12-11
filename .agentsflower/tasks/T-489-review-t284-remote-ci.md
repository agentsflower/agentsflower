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
Outcome: completed
Verdict: partial
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (972 ran / 0 failed / 7 skipped)
- `git diff --check` -> pass (exit 0, no output)
Criteria:
- R-01: pass - the disposable checkout HEAD is exactly d6285089fb27e3a2475d084929a0cde62e519118 with parent 683f408e859a4ff15998c35dc57848a60d3199dc; the incremental diff modifies only the regular file `.agentsflower/docs/release-validation.md`, with no workflow, product, test, state, runtime, remote or deployment path or executable/mode side effect in the commit, and the checkout remained clean at the exact SHA evidence: .agentsflower/tasks/.runtime/T-489.evidence/T-489.commit-shape.txt .agentsflower/tasks/.runtime/T-489.evidence/T-489.artifact-diff.txt .agentsflower/tasks/.runtime/T-489.evidence/T-489.commit-diff-check.txt .agentsflower/tasks/.runtime/T-489.evidence/T-489.final-status.txt
- R-02: pass - the workflow byte-match between the review HEAD and candidate commit shows push/pull_request/workflow_dispatch triggers, contents-read permission, no persisted checkout credentials, tests on ubuntu-latest/macos-latest/windows-latest crossed with Python 3.10/3.11/3.12 under `fail-fast: false`, the exact unittest command, package integration on ubuntu/windows Python 3.12, and MCP integration on ubuntu/windows Python 3.12 with `needs: tests`; the artifact states the narrower package/MCP matrix openly, so no OS, Python, trigger, permission, package or MCP mismatch was papered over evidence: .agentsflower/tasks/.runtime/T-489.evidence/T-489.workflow.txt .agentsflower/tasks/.runtime/T-489.evidence/T-489.release-validation-excerpt.txt .agentsflower/tasks/.runtime/T-489.evidence/T-489.static-review.txt
- R-03: pass - the artifact names the exact minimal command `git push origin 71e1dddbd4321b8c98273b4fc6b4ce361d6f0e28:refs/heads/ci-candidate-71e1ddd`, the canonical origin URL, and the exact target ref; it makes human approval of that ref a precondition, does not use the upstream fork, and does not itself perform or authorize manual dispatch, deployment, tagging, publication or external rollout evidence: .agentsflower/tasks/.runtime/T-489.evidence/T-489.consent-boundary.txt .agentsflower/tasks/.runtime/T-489.evidence/T-489.release-validation-excerpt.txt .agentsflower/tasks/.runtime/T-489.evidence/T-489.workflow.txt
- R-04: pass - local-pass evidence is explicitly labeled local-only rather than remote CI in both the Result and candidate record, the old failing remote run and macOS gap remain visible, and the new candidate section explicitly marks every tests/package/MCP cell missing rather than passed, skipped or remotely verified evidence: .agentsflower/tasks/.runtime/T-489.evidence/T-489.release-validation-excerpt.txt .agentsflower/tasks/.runtime/T-489.evidence/T-489.result-claims.txt .agentsflower/tasks/.runtime/T-489.evidence/T-489.static-review.txt
- R-05: partial - the candidate SHA/tree reasoning, T-483 verify and integrated-acceptance support, tester-pair claims, verbatim consent request, and both check claims are accurate and independently supported, including the reproduced 972-test pass with 7 skips; the gap is that the categorical negative remote statements are not fully bounded: the artifact says remote CI was "not run" and the Result says no push or trigger was performed, while neither states that local-only inspection cannot disprove an external push/trigger and that the remote was not queried, although one clause is bounded as existing "from this task" and I found no local evidence of such a push evidence: .agentsflower/tasks/.runtime/T-489.evidence/T-489.result-claims.txt .agentsflower/tasks/.runtime/T-489.evidence/T-489.claim-support.txt .agentsflower/tasks/.runtime/T-489.evidence/T-489.check-unittest.txt .agentsflower/tasks/.runtime/T-489.evidence/T-489.check-diff.txt .agentsflower/tasks/.runtime/T-489.evidence/T-489.static-review.txt
New defects (outside the task):
- none
Cannot verify, needs:
- Whether any actor outside this task pushed the candidate ref or triggered Actions cannot be disproved from local-only inspection; that would need authorized remote inspection or human-supplied remote run/ref evidence, while this review was forbidden to contact the remote.
Proposed memory updates:
- none
