# T-T-391: Verify recoverable install on write error (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-240 @ d8b12a3082be1db5bafd184a196425dc8ddd90b8
Independent check: none - independent verifier

## Goal

Independently verify T-240's artifact at the exact SHA
`d8b12a3082be1db5bafd184a196425dc8ddd90b8` in a fresh detached
checkout and session. T-240 made install() recoverable on write
errors: Plan records pre-write bytes per written path plus
installer-created dirs and gains rollback(); install()'s write
phase runs inside try/except BaseException -> rollback ->
re-raise; project registration moved after the last write so a
rolled-back run leaves no phantom registry entry.

Procedure, fixed: (1) read the diff and Result; (2) run
test_install.py - the two new error-and-retry tests must pass
(29+ green); (3) independently inject a Plan.copy failure mid
owned-file loop on a disposable target: the install raises, the
target is clean (no .agentsflower, no partial files, no
registry entry), and a plain re-run completes a correct tree;
(4) independently inject a Plan.write failure late (CLAUDE.md
after AGENTS.md merged): rollback restores AGENTS.md
byte-identical to the pre-existing user content and removes
created files; (5) confirm a pre-existing user file the run
overwrote is byte-restored, never deleted.
## Acceptance criteria

- [ ] V-01: Mid-copy-loop failure: rollback cleans the target
  and plain re-run installs correctly - independently
  reproduced.
- [ ] V-02: Retry needs no manual deletion; rolled-back run
  leaves no registry entry.
- [ ] V-03: Overwritten pre-existing user files are byte-restored
  (AGENTS.md asserted); only run-created files are removed.
- [ ] V-04: Both nonzero injection tests execute real failures;
  test_install.py green; install.py + test_install.py scope.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"` -> pass (31 ran / 0 failed / 0 skipped, incl. both new T-240 tests, verified also individually)
- `git diff --check` -> pass
Criteria:
- V-01: pass - independently reproduced: patched Plan.copy to raise OSError(28) at call 7 (the checked test uses call 5) on a disposable fixture repo; install raised, the whole target tree (excluding .git) was byte-identical to the pre-install snapshot, no .agentsflower and no partial files remained; a plain re-run installed a correct tree (VERSION, docs/ai-handoff-protocol.md, tools/gate.py, template-source.json, .claude pointers; user tasks/tools intact). evidence: .agentsflower/tasks/.runtime/T-391.evidence/T-391.verify_t240.py and .agentsflower/tasks/.runtime/T-391.evidence/T-391.verify_t240.out.txt
- V-02: pass - the re-run needed no manual deletion and no --update flag; registry.json (AGENTFLOW_MACHINE_STATE_DIR) contained no entry for the target after the failed run (register_project moved after the last write), and the successful re-run registered it exactly once. evidence: .agentsflower/tasks/.runtime/T-391.evidence/T-391.verify_t240.out.txt
- V-03: pass - injected Plan.write OSError(13) on CLAUDE.md after AGENTS.md was already merged: AGENTS.md restored byte-identical to the committed user content (not deleted, not left merged); an extra injection at .gitignore additionally confirmed run-created CLAUDE.md is removed while pre-existing AGENTS.md/.gitignore keep their bytes; git status --porcelain clean. evidence: .agentsflower/tasks/.runtime/T-391.evidence/T-391.verify_t240.out.txt
- V-04: pass - both nonzero injection tests execute real failures: test_failed_copy_rolls_back_and_plain_retry_installs (OSError at Plan.copy call 5) and test_failed_write_restores_preexisting_user_files (OSError on Plan.write of CLAUDE.md) pass; test_install.py 31/31 green; diff at d8b12a3 touches only .agentsflower/tools/install.py and .agentsflower/tests/test_install.py. evidence: .agentsflower/tests/test_install.py
New defects (outside the task):
- none observed
Cannot verify, needs:
- none
Proposed memory updates:
- none beyond the developer's proposal (install.py is self-cleaning on write failure; plain re-run is the supported recovery path)
