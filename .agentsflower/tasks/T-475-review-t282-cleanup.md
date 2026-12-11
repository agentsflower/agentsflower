# T-475: Review completed-artifact cleanup (review tester)

Role: tester
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-282
Independent check: none - independent reviewer
Verifies: T-282 @ 7bdfbf8afe0d454643abc97a37acd462f8bee500

## Goal

Review-only verification of T-282's completed-artifact cleanup at the exact SHA
`7bdfbf8afe0d454643abc97a37acd462f8bee500` on main itself. The artifact is main
commit 7bdfbf8, which carries the six T-282 evidence files; the worktree cleanup
commit 2176f67d9dc0fa14fbf9b584a74655813b5b70a8 was superseded because its
identical evidence content was relocated to main under the endcheck main-folder
rule. Do not modify anything: review soundness, evidence adequacy, scope and
honesty by checklist.

Read the Result in `.agentsflower/tasks/T-282-completed-artifact-cleanup.md`,
then walk the committed evidence files under
`.agentsflower/tasks/.runtime/T-282.evidence/` and check the named claims
mechanically. Use read-only git and JSON inspection only. Report `fail` only for
a concrete contradiction you can cite, or `partial` with the specific gap.
Expected time-snapshot differences are not defects when the evidence explains
them: T-282 was its own running attempt during the original snapshot and is
`exited` after the orchestrator's endcheck recheck; tester checkouts and tester
ledger rows created after the artifact are outside the cleanup snapshot.

## Read first

- `.agentsflower/tasks/T-282-completed-artifact-cleanup.md` (contract under test, Result at 7bdfbf8afe0d454643abc97a37acd462f8bee500)
- `.agentsflower/tasks/.runtime/T-282.evidence/T-282.inventory.md`
- `.agentsflower/tasks/.runtime/T-282.evidence/T-282.inventory.json`
- `.agentsflower/tasks/.runtime/T-282.evidence/T-282.removal-summary.md`
- `.agentsflower/tasks/.runtime/T-282.evidence/T-282.removal-actions.json`
- `.agentsflower/tasks/.runtime/T-282.evidence/T-282.post-validation.json`

## Allowed files

- `.agentsflower/tasks/.runtime/T-475.evidence/` (evidence output only; name files `T-475.*`)

## Do not touch

- Git refs, worktrees, branches, runtime deletion, product/source files, remotes, pushes, deployment. Review is read-only except for `T-475.evidence`.

## Acceptance criteria

- [ ] R-01: [review] the inventory and removal summary are internally consistent: counts add up, every removal names an owner plus preserved full SHA plus accepted replacement, and keep/remove/update decisions are not contradictory across the JSON, Markdown and Result claims.
- [ ] R-02: [review] replacement mappings are sound on the evidence: replacement tasks are plausible accepted successors or the same accepted artifact, replacement commits are readable, no active task evidence/worktree/unresolved record is marked removed, and the deliberate preservation of dirty historical drafts T-040/T-072/T-186 is justified rather than hidden.
- [ ] R-03: [review] post-validation claims match the artifact-checkout ledger and the captured git/runtime snapshots; any later differences are explicitly classified as expected snapshot drift rather than evidence contradictions.
- [ ] R-04: [review] commit 7bdfbf8 contains the six evidence files plus only T-282 orchestrator bookkeeping; no production/test/doc/source change, remote operation or unrecorded destructive command is hidden in the artifact, and the recorded removal commands match the evidence rows.
- [ ] R-05: [review] no Result claim contradicts the captured evidence; any unsupported ancillary claim is called out precisely.

## Checks

- `git diff --check`

## Result

<!-- Result lines: keep `evidence:` last on a line, only claimed paths after it;
     every claimed path must sit inside `.agentsflower/tasks/.runtime/T-475.evidence/`
     and be named `T-475.*`. Never put bare `N/N` tokens on an `evidence:` line. -->

Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass
Criteria:
- R-01: pass - inventory JSON, inventory Markdown, removal-actions JSON, removal summary, and the T-282 Result table are mechanically consistent: 46 worktrees with 41 removals and 5 keeps, 51 branches with 46 removals and 5 keeps, 2,987 runtime entries with 2,986 keeps and 1 update; all 46 removal rows carry owner, full preserved SHA, and accepted replacement metadata, and planned removals match executed rows. evidence: .agentsflower/tasks/.runtime/T-475.evidence/T-475.mechanical-review.json .agentsflower/tasks/.runtime/T-475.evidence/T-475.review-summary.md
- R-02: pass - every replacement commit is readable and an ancestor of the reviewed artifact; every replacement ledger row is done at the named commit; replacement chains have ledger-visible succession links, including the F22c link for T-231 to T-279; same-artifact rows are done artifacts; no active or blocked task artifact is marked removed; T-040/T-072/T-186 dirty historical drafts are explicitly kept and disclosed. evidence: .agentsflower/tasks/.runtime/T-475.evidence/T-475.mechanical-review.json .agentsflower/tasks/.runtime/T-475.evidence/T-475.review-summary.md
- R-03: pass - post-validation booleans, worktree and branch snapshots, running-attempt snapshot, Stage-10 ledger counts, pool tail rows, and cleanup tally all match the artifact-checkout evidence; later differences are exactly the expected snapshot drift (T-282 now exited, T-474/T-475 tester worktrees/evidence added), and no inventory evidence directory or runtime entry is missing. evidence: .agentsflower/tasks/.runtime/T-475.evidence/T-475.mechanical-review.json .agentsflower/tasks/.runtime/T-475.evidence/T-475.review-summary.md
- R-04: pass - commit 7bdfbf8 adds exactly the six T-282 evidence files and appends only the T-282 task Result bookkeeping, with no production/test/doc/source change; evidence content is identical to superseded worktree commit 2176f67; recorded commands are only the matching git worktree removals, merge-aware git branch removals, and one successful git worktree prune, all with exit 0 and no recorded errors. evidence: .agentsflower/tasks/.runtime/T-475.evidence/T-475.mechanical-review.json .agentsflower/tasks/.runtime/T-475.evidence/T-475.git-diff-check.txt
- R-05: pass - no T-282 Result claim contradicts the captured evidence, and I found no unsupported ancillary claim requiring a caveat; the Change reference to 2176f67 is readable and its evidence content is identical in reviewed main commit 7bdfbf8. evidence: .agentsflower/tasks/.runtime/T-475.evidence/T-475.mechanical-review.json .agentsflower/tasks/.runtime/T-475.evidence/T-475.review-summary.md
New defects (outside the task):
- none
Cannot verify, needs:
- none
Proposed memory updates:
- none
