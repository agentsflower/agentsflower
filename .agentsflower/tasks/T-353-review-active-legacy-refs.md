# T-353: Review active legacy references (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-279 @ 651e6f4c540e7923e8cff88a16c913b325c07015
Independent check: none - independent reviewer

## Goal

Independent review of T-279's attempt-4 artifact at the exact SHA
`651e6f4c540e7923e8cff88a16c913b325c07015` in a fresh detached
checkout. This is REVIEW, not functional testing: read the diff
closely and judge scope fidelity, correctness of each edit, and
completeness of the sweep. Report findings; do not modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - only the three named docs changed
  (protocol.md, graft.md, graft-integration-spec.md); no code, test,
  state or other file touched.
- [ ] R-02: Correctness - the marker names at protocol.md:318 now
  match install.py's live markers; the graft.md and spec edits are
  literally accurate (enable path exists as named; `AGENTFLOW_GRAFT`
  is indeed unread by any code at this SHA).
- [ ] R-03: Completeness - independently re-scan live files for
  missed same-class drift: stale marker names elsewhere, other
  unimplemented env-var claims, `.agentflow` layout refs in files the
  contract swept.
- [ ] R-04: Honesty of "not implemented" annotations - they are
  additions inside doc prose, clearly marked, not presenting the
  unimplemented var as usable; the shipped opt-in is named correctly.
- [ ] R-05: No hidden edits - no rewording beyond factual correction,
  no dropped content, no formatting churn.
- [ ] R-06: The Result's own claims are accurate - spot-check its
  kept-line enumeration and its pre-existing-failure reproduction
  claims against the tree.

## Checks

- `git diff --check`
- `git show --stat 651e6f4c540e7923e8cff88a16c913b325c07015`

## Result
