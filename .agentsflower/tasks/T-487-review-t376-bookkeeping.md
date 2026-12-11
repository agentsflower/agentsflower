# T-487: Review Stage-10 release bookkeeping (review tester)

Role: tester
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-376
Independent check: none - independent reviewer
Verifies: T-376 @ 430b65f27e0579e76f8c747c6ed82d3a87bcd52d

## Goal

Review-only verification of T-376's Stage-10 release-bookkeeping artifact at exact SHA
`430b65f27e0579e76f8c747c6ed82d3a87bcd52d` in the disposable checkout. Assess scope, completeness, semantic accuracy,
release-note usefulness, decision-record honesty and the accuracy of the Result's claims
by checklist. Do not modify the checked artifact or product state.

The artifact commit intentionally does not carry the T-376 Result. Read the current
main Task File `E:/Projects/AgentFlow/code/.agentsflower/tasks/T-376-stage10-release-bookkeeping.md`
for the claims under test; the copy in the artifact checkout is contract text only.
Report `fail` only for a concrete contradiction you can cite, or `partial` with the
specific gap. Preserve review notes and any command output under
`.agentsflower/tasks/.runtime/T-487.evidence/` with `T-487.*` names. In Result evidence
lines, cite only `T-487.*` evidence paths and do not use bare score-like tokens after
`evidence:`.

## Read first

- `.agentsflower/tasks/T-376-stage10-release-bookkeeping.md` (contract under test; Result is in the main folder)
- `CHANGELOG.md` (artifact under review, especially the new 2.19.0 entry and coverage index)
- `.agentsflower/VERSION`, `README.md`, `.agentsflower/state/decisions.md` (artifact under review)
- `.agentsflower/docs/project-rules.md` and root `AGENTS.md` (bookkeeping rule)
- `git log --first-parent --merges` around the Stage-10 release range (independent census input)

## Allowed files

- `.agentsflower/tasks/.runtime/T-487.evidence/` (evidence output only; name files `T-487.*`)

## Do not touch

- Git refs, worktrees, branches, product/source files, Task Files other than this task's own Result, state files, ledger rows, remotes, pushes, deployment. Review is read-only except for `T-487.evidence` and this task's Result.

## Acceptance criteria

- [ ] R-01: [review] the exact commit is inspectable and narrowly scoped: only the four Allowed bookkeeping files changed, the README change is badge-only, and no hidden product, test, state, runtime, remote or deployment side effect exists.
- [ ] R-02: [review] the 2.19.0 CHANGELOG entry is semantically accurate and useful: grouped landed-change notes correspond to actual merged work, installed-project migration notes are concrete, and the full merge coverage index neither omits landed template-owned Stage-10 work nor claims unmerged work.
- [ ] R-03: [review] VERSION is a single coherent release bump and README synchronization is correct; any remaining version surfaces (including the root AGENTS.md template block) are accurately classified rather than silently misrepresented.
- [ ] R-04: [review] the dated decisions.md entry honestly records the pool-level batch exception/deviation, ties it to the bookkeeping sweep, and does not create an unauthorized precedent for omitting bookkeeping in future contracts.
- [ ] R-05: [review] the Result's claims, checks, SHA validation count and found-not-fixed statement are supported by the artifact and preserved evidence; scoped checks are clean in the exact-SHA checkout modulo precisely identified environmental facts.

## Checks

- `python -c "import re,pathlib; v=pathlib.Path('.agentsflower/VERSION').read_text().strip(); assert 'version-'+v in pathlib.Path('README.md').read_text(encoding='utf-8'), 'README badge out of sync with VERSION'"` - R-03, R-05
- `git diff --check` - R-01, R-05

## Result
