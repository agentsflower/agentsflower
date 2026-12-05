# T-T-390: Review final-release verification conventions (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-276 @ 059c28d43d146e158b4423457d838b7bd1cdba46
Independent check: none - independent reviewer

## Goal

Review-only verification of T-276's artifact at the exact
SHA `059c28d43d146e158b4423457d838b7bd1cdba46` in a fresh
detached checkout and session. Do not modify anything.

Read `git show 059c28d43d146e158b4423457d838b7bd1cdba46` and
judge:

- Convention accuracy: the documented rules match what gate.py
  actually enforces post-T-275 - exact-SHA Verifies binding,
  "independent check pending" on stale SHAs, the
  `none - T-NNN` carrier rule with its literal failure text,
  plain-`none` adding no check.
- Doc completeness: release-validation.md covers landed-artifact
  verification, local vs remote-CI provenance labels, and the
  recorded-as-missing rule for absent remote runs.
- Tests: the 6 new cases assert nonzero behavior/text (no
  vacuous asserts); doc-convention tests pin literal phrases
  that exist in the docs.
- Scope: release-validation.md + ai-handoff-protocol.md +
  test_done_gate.py only; ledger_done moved to Base without
  behavior change.
- Honesty: every Result claim matches the code; the
  release-records disclosure is accurate.
## Acceptance criteria

- [ ] R-01: Documented conventions match enforced gate
  behavior exactly (literal failure text cited correctly).
- [ ] R-02: Both doc sections make all three claimed rules.
- [ ] R-03: Six tests are nonzero and pin real text/behavior.
- [ ] R-04: Diff scope is the three allowed files; ledger_done
  move is behavior-neutral.
- [ ] R-05: No Result claim contradicts the code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (clean, no output on the detached checkout of 059c28d43d146e158b4423457d838b7bd1cdba46)
- supplementary: `python -m unittest discover -s .agentsflower/tests` -> pass (814 ran / 0 failed / 6 skipped); `python -m unittest discover -s .agentsflower/tests -k VerificationConventionTests` -> pass (6/6 green)
Criteria:
- R-01: pass - gate.py evaluate/_verifies binds Independent check: tester to a done tester whose Verdict: pass names the task and its exact full Change SHA (gate.py ~line 908, _verifies ~1016); a verdict on any other (pre-merge) SHA yields "independent check pending: no done tester task with Verdict pass for T-001 @ <sha>" (line ~910). The none - T-NNN carrier rule in none_ref_problems requires every ref done with a resolvable verified artifact and every changed path inside a referenced artifact main...<sha> set, content-identical; the doc-quoted literal "needs a fresh independent check (Independent check: tester)" is the gate exact text (lines 826, 843, 846). Plain none - <reason> returns []. Protocol wording matches this behavior verbatim.
- R-02: pass - .agentsflower/docs/release-validation.md "Verification conventions" states all three rules: landed artifact (merge-result SHA) gets a fresh Tester pass and fresh review; provenance labels local and remote CI on every evidence line; a remote run that did not happen "is written down as missing ... never implied by a green local run" (also step 4: "a cell that did not run is recorded as missing, not skipped"). evidence: .agentsflower/tasks/.runtime/T-390.evidence/T-390.doc-section.txt
- R-03: pass - the 6 VerificationConventionTests cases are nonzero: 3 behavioral (assert returncode zero and nonzero plus literal "independent check pending" and the new SHA in stdout) and 3 doc-convention (assertIn literal phrases verified present in the docs). All 6 ran green. evidence: .agentsflower/tasks/.runtime/T-390.evidence/T-390.new-tests.txt
- R-04: pass - git show --stat lists exactly .agentsflower/docs/ai-handoff-protocol.md, .agentsflower/docs/release-validation.md, .agentsflower/tests/test_done_gate.py; ledger_done moved CarrierRefTests to Base verbatim (docstring reworded only, code identical) = behavior-neutral. evidence: .agentsflower/tasks/.runtime/T-390.evidence/T-390.show-stat.txt
- R-05: pass - T-276 Result claims re-verified against the code: the quoted doc phrases exist verbatim, the carrier-rule description matches none_ref_problems, and the claimed suite count reproduced exactly (Ran 814 tests, OK skipped=6). Release-records disclosure accurate: the changelog, VERSION file and decisions log untouched and outside the task Allowed files.
New defects (outside the task):
- none in the artifact itself; release-metadata serialization (changelog entry, VERSION bump, decisions-log entry per project rules) remains pending Orchestrator work as disclosed in the checked Result - outside this task's scope.
Cannot verify, needs:
- none
Proposed memory updates:
- none
