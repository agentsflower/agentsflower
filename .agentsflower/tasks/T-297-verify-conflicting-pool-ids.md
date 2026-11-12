# T-297: Verify conflicting pool IDs refused (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Verifies: T-232 @ 0bc6a02353746317f2c964fe6f0303477ea104b2
Independent check: none - independent verifier

## Goal

Independently verify T-232's artifact at the exact SHA
`0bc6a02353746317f2c964fe6f0303477ea104b2` in a fresh detached checkout
and session. T-232 made `register_task_pool` refuse ID collisions with
different contract content BEFORE any write (F01a), preserving the
existing task's status/Result/SHA.

Procedure, fixed: (1) in the checkout, build a minimal register_task_pool
fixture per the code's own signature (temp root + a task record);
(2) register a pool reusing an existing ID with DIFFERENT contract
content -> refused before write, error names the ID; (3) verify the
existing record's file/bytes are unchanged; (4) register an all-new-ID
pool -> succeeds; (5) mutation: drop the conflict check and confirm the
new tests FAIL; (6) baseline at the parent commit shows the overwrite;
(7) run the Checks.

## Acceptance criteria

- [ ] V-01: Conflicting-ID registration is refused BEFORE any write;
  the error names the conflicted ID.
- [ ] V-02: The existing task's status/Result/SHA bytes are identical
  after the refusal.
- [ ] V-03: An all-new pool still registers normally.
- [ ] V-04: `python -m unittest discover -s .agentsflower/tests -p
  "test_studio.py"` passes; regression cases execute.
- [ ] V-05: Mutation check - removing the conflict check makes the new
  tests FAIL; restore and confirm green.
- [ ] V-06: Pre-fix baseline - at the parent commit the same fixture
  overwrites/duplicates (the defect); before/after evidence.
- [ ] V-07: `git diff --check` clean; the known environmental
  test_install.py failure is not a defect of this artifact.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (130 passed / 0 failed; evidence: check_test_studio.txt)
- `python -m unittest discover -s .agentsflower/tests` -> fail (693 passed / 2 failed, 6 skipped in 701; evidence: check_full_suite.txt) - the 2 failures are not defects of this artifact: test_install.test_git_init_dry_run_creates_nothing is the known environmental failure (install.py/test_install.py untouched by the commit, reproduces standalone at this SHA) and test_run_task.test_a_dead_workers_attempt_recovers_and_the_successor_is_told is load flakiness (single test passes; whole file 68/68 passes alone, evidence: check_test_run_task.txt)
- `git diff --check` -> pass (clean; working tree also clean, HEAD 0bc6a02353746317f2c964fe6f0303477ea104b2)
Criteria:
- V-01: pass - - - independent fixture (direct register_task_pool call on a minimal temp root + task record): pool reusing existing T-900 with different contract returned ok:False, error "Task pool refused: conflicting existing task IDs: T-900", conflicts=[T-900], registered=[]; the non-conflicting sibling T-901 in the same refused pool was not written (no T-901-*.md, no T-901.plan.json, no ledger row), proving refusal before any write - - evidence: .agentsflower/tasks/.runtime/T-297.evidence
- V-02: pass - - - existing T-900 file byte-identical after refusal including appended Outcome/Change lines (sha256 f4d2187f...d7f6 unchanged) and state/tasks.md byte-identical - - evidence: .agentsflower/tasks/.runtime/T-297.evidence
- V-03: pass - - - all-new pool [T-901] registers ok with registered=[T-901] and task file created - - evidence: .agentsflower/tasks/.runtime/T-297.evidence
- V-04: pass - - - test_studio.py 130/130 pass; new test_batch_register_pool_refuses_conflicting_existing_ids executes (fails under mutation, passes restored); mutation_restored.txt - - evidence: .agentsflower/tasks/.runtime/T-297.evidence
- V-05: pass - - - mutation copy with the conflict-check block removed: new test FAILS (expected 400, got 200, both IDs registered); pristine studio.py restored: test OK; mutation_restored.txt - - evidence: .agentsflower/tasks/.runtime/T-297.evidence
- V-06: pass - - - same fixture against parent-commit 787f042 studio.py: r2 ok:True, T-900 silently overwritten (bytes differ, sha256 changed), T-901 file/plan/ledger written - defect reproduced; vs fixture_head.json - - evidence: .agentsflower/tasks/.runtime/T-297.evidence
- V-07: pass - git diff --check exit 0; only full-suite failures are the known environmental test_install dry-run failure (files untouched by this commit) and a flaky run_task launcher timing test that passes in isolation
New defects (outside the task):
- test_run_task.py launcher tests are timing-sensitive under suite load on Windows: the dead-worker recovery test failed once in the 701-test run (launch rc 1 != 0) and a separate run showed "attempt did not reach 'exited'" on a fake-codex attempt; both pass in isolated runs - likely poll timeouts under parallel load, not a deterministic regression
Cannot verify, needs:
- none
Proposed memory updates:
- .agentsflower/state/known-issues.md - 2026-11-12: confirm T-232's proposal - test_install.test_git_init_dry_run_creates_nothing fails pre-existing on Windows (dry-run plan lacks "git commit" action); also observed flaky timing failures in test_run_task.py under full-suite load, passing in isolation
