# T-321: Verify review landed SHA (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-275 @ 9751465ec3763a29af035ec148b5986bc605ae9b
Independent check: none - independent verifier

## Goal

Independently verify T-275's artifact at the exact SHA `9751465ec3763a29af035ec148b5986bc605ae9b` in a fresh
detached checkout and session. T-275 made the gate verify carrier tasks honestly: "Independent check: none - T-NNN" requires the referenced task done AND the carrier diff content-equivalent to the verified artifact; a merge-resolution difference demands a fresh tester.

Procedure, fixed: (1) read the changed code and its caller surface at
this SHA; (2) drive the changed behavior with real inputs proving the
fixed semantics; (3) check error/edge paths are unchanged; (4) run the
Checks; (5) mutation check - temporarily break the fix and confirm the
new tests fail, restore, confirm green; (6) pre-fix baseline - drive the
same inputs on the parent commit and show the defect reproduced there;
(7) exercise the real caller chain end-to-end, not only unit seams.

## Acceptance criteria

- [ ] V-01: Carrier with none - T-NNN, referenced task done, identical
  content on relevant paths -> verify passes as before.
- [ ] V-02: Carrier whose merge resolution produced content not in the
  verified artifact -> verify fails with a reason naming the needed
  fresh check.
- [ ] V-03: none - plain reason without a task ref keeps current behavior.
- [ ] V-04: none - T-NNN whose referenced task is NOT done fails.
- [ ] V-05: Regression coverage executes nonzero cases for the four
  scenarios above.
- [ ] V-90: Mutation check - temporarily break the fix and confirm the
  new tests fail; restore and confirm green.
- [ ] V-91: Pre-fix baseline - the same inputs on the parent commit
  reproduce the original defect; show before/after evidence.
- [ ] V-92: `git diff --check` clean; the known environmental
  test_git_init_dry_run_creates_nothing failure is not a defect of this
  artifact (documented: temp fixtures sit inside the user-profile git
  work tree on this host, fails identically on the unmodified base).
- [ ] V-93: Caller chain - drive the change through its real entry
  point/caller end-to-end and confirm the fixed semantics reach the
  caller's observable output.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_gate.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_gate.py"` -> fail (0 ran, exit 5 "NO TESTS RAN"): no file named test_gate.py exists under .agentsflower/tests at this SHA or anywhere in `git log --all` - a defect in this task's own Checks line (presumably meant test_done_gate.py), not in the verified artifact; I ran the artifact's real test file: 32 passed / 0 failed - evidence: .agentsflower/tasks/.runtime/T-321.evidence/T-321.checks.txt
- `git diff --check` -> pass (empty, exit 0; `git diff --check HEAD~1..HEAD` also clean; reviewed detached at 9751465ec3763a29af035ec148b5986bc605ae9b) - evidence: .agentsflower/tasks/.runtime/T-321.evidence/T-321.checks.txt
Criteria:
- V-01: pass - CarrierRefTests.test_equivalent_carrier_passes ok at the artifact SHA: a carrier merging the verified artifact unchanged passes `gate.py verify` exit 0; the same equivalent carrier also passes under the parent code, so the pass path is unchanged - evidence: .agentsflower/tasks/.runtime/T-321.evidence/T-321.test_done_gate.verbose.txt and .agentsflower/tasks/.runtime/T-321.evidence/T-321.baseline_edge.txt
- V-02: pass - test_divergent_resolution_fails and test_content_outside_the_verified_set_fails ok; independently driven end-to-end: the divergent carrier through real `gate.py verify` exits 1 printing "merge resolution differs from the verified artifact (src/probe.txt): needs a fresh independent check (Independent check: tester)" - evidence: .agentsflower/tasks/.runtime/T-321.evidence/T-321.baseline_edge.txt
- V-03: pass - test_plain_reason_keeps_the_old_rule ok: a mutated carrier with `none - mechanical carry, the full suite re-ran` (no T-NNN token) still verifies exit 0; the `elif ind.startswith("none")` dispatch (gate.py:890-893) keeps the old else-branch error for missing/malformed values - evidence: .agentsflower/tasks/.runtime/T-321.evidence/T-321.test_done_gate.verbose.txt
- V-04: pass - test_reference_not_done_fails ok ("cites T-002, which is 'ready', not done"); driven edge cases also fail closed: a ref absent from the ledger ("'not in the ledger', not done"), a done tester ref with Verdict fail ("names no verified artifact: needs a fresh independent check"), and a divergent developer-Change ref - evidence: .agentsflower/tasks/.runtime/T-321.evidence/T-321.baseline_edge.txt
- V-05: pass - CarrierRefTests runs 6 nonzero cases covering all four contract scenarios (equivalent tester-ref pass, divergent-resolution fail, outside-the-verified-set fail, reference-not-done fail, plain-reason pass, developer-Change reference) on real disposable git repositories through the real verify subprocess - evidence: .agentsflower/tasks/.runtime/T-321.evidence/T-321.test_done_gate.verbose.txt
- V-90: pass - mutation `bad += none_ref_problems(ind, shas, changed_by)` -> `bad += []` in the disposable checkout: exactly the 3 fail-expecting CarrierRefTests fail (AssertionError "0 == 0" - verify wrongly passed), the 3 pass-expecting tests stay green; `git checkout` restore -> 6/6 ok and worktree clean - evidence: .agentsflower/tasks/.runtime/T-321.evidence/T-321.mutation.txt and .agentsflower/tasks/.runtime/T-321.evidence/T-321.mutation_restored.txt
- V-91: pass - identical divergent-carrier fixture driven through the parent's gate.py (from `git show HEAD~1`; the commit changes nothing else under tools/): `gate.py verify` exits 0 "T-003 verify #1: PASS" - the unverified conflict resolution lands; the same fixture through the artifact's gate.py exits 1 naming the needed fresh check - evidence: .agentsflower/tasks/.runtime/T-321.evidence/T-321.baseline_edge.txt
- V-92: pass - `git diff --check` clean; whole suite `python -m unittest discover -s .agentsflower/tests` -> 706 ran / 1 failed / 6 skipped, sole failure test_install.InstallTests.test_git_init_dry_run_creates_nothing = the documented environmental defect (%TEMP% sits inside the C:\Users\Win10Pro git work tree so the dry-run probe sees the ambient HEAD and plans no 'git commit'); install.py and test_install.py are byte-identical to the base since the commit touches only gate.py and test_done_gate.py - evidence: .agentsflower/tasks/.runtime/T-321.evidence/T-321.whole_suite.txt
- V-93: pass - the fix lives in evaluate() (gate.py:890-891) and was reached through the real entry point `python <root>/.agentflow/tools/gate.py verify T-003` run as a subprocess on disposable projects: the caller's observable output (exit code plus printed FAIL reasons) shows the fixed semantics; the production caller chain is accept.py:148 invoking `gate.py verify`, so the refusal also surfaces at acceptance - evidence: .agentsflower/tasks/.runtime/T-321.evidence/T-321.baseline_edge.txt
New defects (outside the task):
- This task's Checks line `-p "test_gate.py"` names a file that never existed in this repository; the verbatim command exits 5 with "NO TESTS RAN". A contract defect in T-321 (presumably `test_done_gate.py`), not in the verified artifact - the artifact's own check `test_done_gate.py` passes 32/32.
- Pre-existing observations confirmed, unchanged by this diff: tick.py still suggests 'accept' for any `none*` developer task without resolving T-NNN refs (advisory only - gate.py verify is the real gate), and the multi-reference `none` reason uses the strict generalization the artifact's Result documented.
Cannot verify, needs:
- nothing; review performed on detached HEAD 9751465ec3763a29af035ec148b5986bc605ae9b in disposable checkout t-275-review-landed-sha.t-321; mutation applied and restored, `git status --porcelain` empty, the developer's worktree and branch untouched.
Proposed memory updates:
- none
