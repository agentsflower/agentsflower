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
Outcome: completed
Verdict: fail
Checks:
- `python -c "import re,pathlib; v=pathlib.Path('.agentsflower/VERSION').read_text().strip(); assert 'version-'+v in pathlib.Path('README.md').read_text(encoding='utf-8'), 'README badge out of sync with VERSION'"` -> pass (exit 0)
- `git diff --check` -> pass (exit 0, no output)
Criteria:
- R-01: pass - exact HEAD matched the Verifies SHA; the commit diff contains only the four Allowed bookkeeping files, the README hunk is badge-only, and no additional product, test, runtime, remote or deployment side effect is visible in the artifact evidence. evidence: .agentsflower/tasks/.runtime/T-487.evidence/T-487.commit-scope.txt .agentsflower/tasks/.runtime/T-487.evidence/T-487.review-notes.txt
- R-02: pass - the independent census found all 68 first-parent Stage-10 landing merges cited with zero missing, plus exactly 3 reachable carrier-integration merges for 71 unique cited merge SHAs; carrier originals match, grouped notes correspond to the merged subjects/file sets, test-only work is labelled, and the migration notes give concrete installed-project actions. evidence: .agentsflower/tasks/.runtime/T-487.evidence/T-487.merge-census.txt .agentsflower/tasks/.runtime/T-487.evidence/T-487.merge-file-table.txt .agentsflower/tasks/.runtime/T-487.evidence/T-487.carrier-evidence.txt .agentsflower/tasks/.runtime/T-487.evidence/T-487.task-claim-crosscheck.txt .agentsflower/tasks/.runtime/T-487.evidence/T-487.review-notes.txt
- R-03: partial - VERSION 2.19.0 and the README badge are synchronized and the root AGENTS.md 2.18.2 drift is accurately disclosed, but RELEASE_NOTES.md remains titled for AgentsFlower 2.18.0 with v2.18.0 publish instructions; prior project verification treats RELEASE_NOTES.md as release metadata, and neither the artifact nor the T-376 Result classifies that remaining stale surface. evidence: .agentsflower/tasks/.runtime/T-487.evidence/T-487.release-notes-surface.txt .agentsflower/tasks/.runtime/T-487.evidence/T-487.version-surfaces.txt .agentsflower/tasks/.runtime/T-487.evidence/T-487.result-claims.txt
- R-04: fail - steps: compare decisions.md line 5, which says workers disclosed missing release bookkeeping in Found-not-fixed "for example T-269 and T-354", with the preserved T-354 Task File; expected the cited T-354 example to contain that disclosure, got no such disclosure - T-354's only bookkeeping hit is unrelated "limit bookkeeping for holds" in Read first, and its Found-not-fixed block discusses watchdog/check-tolerance flakes. evidence: .agentsflower/tasks/.runtime/T-487.evidence/T-487.decision-support.txt .agentsflower/tasks/.runtime/T-487.evidence/T-487.bookkeeping-disclosure-scan.txt
- R-05: pass - the Result's Change SHA and file claims match the artifact, both prescribed checks pass in the exact-SHA checkout, the 71-SHA validation count and no-unmerged-work claim are independently confirmed, and the root-AGENTS found-not-fixed statement is factually supported; a supplemental committed-diff whitespace check also exits 0. evidence: .agentsflower/tasks/.runtime/T-487.evidence/T-487.result-claims.txt .agentsflower/tasks/.runtime/T-487.evidence/T-487.check-version-badge.txt .agentsflower/tasks/.runtime/T-487.evidence/T-487.check-diff.txt .agentsflower/tasks/.runtime/T-487.evidence/T-487.check-committed-diff.txt .agentsflower/tasks/.runtime/T-487.evidence/T-487.merge-census.txt
New defects (outside the task):
- none outside the checked artifact; the RELEASE_NOTES.md classification gap and the false T-354 example are inside the reviewed bookkeeping artifact.
Cannot verify, needs:
- none
Proposed memory updates:
- Consider recording that release-bookkeeping reviews must inventory all static release-metadata surfaces, including RELEASE_NOTES.md and AGENTS.md, and verify examples cited in decision records against preserved task evidence.
