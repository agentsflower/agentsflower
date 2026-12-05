# T-T-389: Verify final-release verification conventions (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-276 @ 059c28d43d146e158b4423457d838b7bd1cdba46
Independent check: none - independent verifier

## Goal

Independently verify T-276's artifact at the exact SHA
`059c28d43d146e158b4423457d838b7bd1cdba46` in a fresh detached
checkout and session. T-276 (F24) documented and test-pinned the
landed-artifact verification convention: release-validation.md's
new "Verification conventions" section says the landed
merge-result SHA gets the fresh Tester pass + review (not the
pre-merge SHA), every evidence line carries local or remote-CI
provenance, and a remote run that did not happen is recorded as
missing; ai-handoff-protocol.md's Acceptance bullet documents
the exact-SHA `Verifies` binding and the `none_ref_problems`
carrier rule; test_done_gate.py gains 6 VerificationConventionTests
(3 gate-behavior + 3 doc-convention).

Procedure, fixed: (1) read the diff and Result; (2) run
test_done_gate.py - the 6 new tests must pass; (3) behaviorally
drive the gate's independent-check binding: a done tester with
Verdict:pass bound to the exact checked SHA satisfies
`Independent check: tester`; the same verdict bound to a
pre-merge SHA fails with "independent check pending"; no done
tester fails; (4) drive the `none - T-NNN` carrier rule: every
named task done + changed paths inside a referenced artifact's
change set content-identical passes, else the literal failure
text "needs a fresh independent check (Independent check:
tester)"; (5) read the two doc sections and confirm each
pinned claim is actually stated.
## Acceptance criteria

- [ ] V-01: The three gate-behavior tests reproduce: exact-SHA
  pass accepted, pre-merge-SHA pass rejected as stale, no-tester
  rejected.
- [ ] V-02: The carrier rule (`none - T-NNN`) enforced with the
  literal failure text; a plain `none - <reason>` adds no check.
- [ ] V-03: release-validation.md states landed-artifact +
  provenance + missing-remote claims; protocol documents the
  exact-SHA binding and carrier rule.
- [ ] V-04: 6 nonzero VerificationConventionTests execute;
  test_done_gate.py green; scope is the three files.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_done_gate.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_done_gate.py"` -> pass (43 ran / 0 failed, at the Verifies SHA)
- `git diff --check` -> pass (clean, exit 0)
Criteria:
- V-01: pass - reproduced independently of the shipped tests by driving gate.py verify in disposable fixture projects: a done tester with Verdict:pass bound to the exact Change SHA satisfies Independent check: tester (verify PASS rc=0); the same verdict bound to a pre-merge SHA is rejected rc=1 with "independent check pending: no done tester task with Verdict pass for T-001 @ <new sha>"; no done tester is rejected the same way - evidence: .agentsflower/tasks/.runtime/T-389.evidence/T-389.drive_output.txt .agentsflower/tasks/.runtime/T-389.evidence/T-389.verification_convention_tests.txt
- V-02: pass - carrier rule driven: every named task done plus changed paths inside the referenced artifact's change set with identical content passes rc=0; a divergent merge resolution and a path outside the verified set each fail with the literal text "needs a fresh independent check (Independent check: tester)"; a done reference that names no verified artifact fails with the same literal text; a not-done reference fails too, under the gate's own "cites T-002, which is 'ready', not done" wording (pre-existing F21a diagnostic); a plain none-reason names no task and adds no check (PASS rc=0 even with mutated content) - evidence: .agentsflower/tasks/.runtime/T-389.evidence/T-389.drive_output.txt
- V-03: pass - release-validation.md "Verification conventions" states the landed-artifact claim (the merge result, not the pre-merge SHA alone; a fresh Tester pass and a fresh review bound to its own SHA), the provenance split (local machine/OS/Python vs remote CI workflow/run-id/ref), and the missing-remote rule (written down as missing, never implied by a green local run; step 4 records a not-run cell as missing on the landed artifact); ai-handoff-protocol.md's Acceptance bullet documents the exact-SHA Verifies binding (a verdict on a different pre-merge artifact is stale evidence) and the none-T-NNN carrier rule with the same literal failure text - evidence: .agentsflower/tasks/.runtime/T-389.evidence/T-389.doc_release_validation.txt .agentsflower/tasks/.runtime/T-389.evidence/T-389.drive_output.txt
- V-04: pass - 6 nonzero VerificationConventionTests execute and pass (3 gate-behavior, 3 doc-convention); test_done_gate.py green 43/43; change scope at 059c28d is exactly the three files (ai-handoff-protocol.md, release-validation.md, test_done_gate.py, per git show --stat) - evidence: .agentsflower/tasks/.runtime/T-389.evidence/T-389.verification_convention_tests.txt .agentsflower/tasks/.runtime/T-389.evidence/T-389.check1_test_done_gate.txt
New defects (outside the task):
- none observed.
Cannot verify, needs:
- nothing - all criteria verified at 059c28d43d146e158b4423457d838b7bd1cdba46 in a clean detached checkout.
Proposed memory updates:
- none.
