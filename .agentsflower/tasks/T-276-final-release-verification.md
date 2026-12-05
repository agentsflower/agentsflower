# T-276: Final-release verification (F21b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-275
Independent check: tester
Branch: t-276-final-release-verification
Worktree: E:/Projects/AgentFlow/worktrees/t-276-final-release-verification
Resume: none

## Goal

Release verification must distinguish local evidence from remote CI and re-verify the actually-landed artifact: update `release-validation` conventions and tester contract requirements so a merged artifact's final check runs on the landed SHA (per T-275), and release records never claim remote CI that did not run.

## Read first

- `.agentsflower/docs/release-validation.md` (or closest existing doc)
- `.agentsflower/docs/ai-handoff-protocol.md` (acceptance/verification sections)
- `.agentsflower/tools/gate.py`, `accept.py` (T-275 landed-SHA machinery) reference

## Allowed files

- `.agentsflower/docs/`
- `.agentsflower/tests/test_done_gate.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] F-01: Release-validation docs require a fresh Tester+review on the full landed
  artifact, not the pre-merge SHA alone.
- [ ] F-02: Local-suite and remote-CI claims are textually distinguished; a missing remote run is
  recorded as missing, not implied.
- [ ] F-03: Tester contract conventions match what the gate enforces after T-275.
- [ ] F-04: Regression coverage executes nonzero verification-convention cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: 059c28d43d146e158b4423457d838b7bd1cdba46 on t-276-final-release-verification
Files:
- .agentsflower/docs/release-validation.md - new "Verification conventions" section: the landed artifact (merge-result SHA on main) is what gets a fresh Tester pass and fresh review, not the pre-merge SHA alone; every evidence line names provenance `local` (machine/OS/Python) or `remote CI` (workflow, run id/URL, ref), and a remote run that did not happen is recorded as missing, never implied by a green local run. "How to obtain" step 4 now records the ref and a not-run cell as missing.
- .agentsflower/docs/ai-handoff-protocol.md - Acceptance verify-requirements bullet now documents the post-T-275 tester contract: `Independent check: tester` binds a `done` Tester with `Verdict: pass` to this exact SHA (a verdict on a different/pre-merge artifact is stale evidence); `none - T-NNN` requires every named task done with a resolvable verified artifact and every changed path inside a referenced artifact's change set, content-identical - else "needs a fresh independent check (Independent check: tester)"; a plain `none - <reason>` adds no check. Successors item 1 notes the merge-only carrier rule applies.
- .agentsflower/tests/test_done_gate.py - `ledger_done` moved to `Base` for reuse; new `VerificationConventionTests` (6 tests): exact-SHA tester pass satisfies `Independent check: tester`, a tester pass bound to a pre-merge SHA fails "independent check pending", no done tester fails; plus doc-convention cases pinning the landed-artifact rule, the local/remote-CI provenance rule and the protocol's carrier-rule wording to the gate's literal failure text.
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (814 ran / 0 failed, 6 skipped)
- `git diff --check` -> pass (clean)
Criteria:
- F-01: pass - evidence: .agentsflower/docs/release-validation.md "Verification conventions" - "The landed artifact is what gets verified ... not the pre-merge SHA alone ... a fresh Tester pass and a fresh review bound to its own SHA"; pinned by test_release_doc_demands_a_fresh_check_on_the_landed_artifact.
- F-02: pass - the doc section "Local and remote CI evidence are different claims" distinguishes provenance labels local versus remote CI (workflow, run id or URL, ref); a remote run that did not happen is written down as missing and never implied by a green local run; pinned by test_release_doc_separates_local_and_remote_claims. evidence: .agentsflower/docs/release-validation.md
- F-03: pass - the protocol Acceptance bullet documents exactly what the gate enforces after T-275 (exact-SHA Verifies binding plus the none_ref_problems carrier rule with the same "needs a fresh independent check" failure text); verified behaviorally by test_tester_pass_for_the_exact_sha_satisfies_the_contract, test_tester_pass_for_a_pre_merge_sha_is_stale, test_no_done_tester_fails_the_contract and textually by test_protocol_tester_contract_matches_the_gate. evidence: .agentsflower/docs/ai-handoff-protocol.md
- F-04: pass - evidence: .agentsflower/tests/test_done_gate.py - VerificationConventionTests runs 6 nonzero cases (3 gate-behavior, 3 doc-convention), all executed and green in the 814-test suite run.
Found, not fixed:
- Release-record files (CHANGELOG.md, .agentsflower/VERSION, .agentsflower/state/decisions.md) were left untouched: outside Allowed files and decisions.md is Canonical Memory a worker never writes. Release metadata for this doc-conventions change is for the Orchestrator's serialization (same scope as T-279's doc-only protocol fix).
Proposed memory updates:
- none (worker role writes no Canonical Memory)
