# T-481: Verify operational-path evidence (functional tester)

Role: tester
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-467
Independent check: none - independent verifier
Verifies: T-467 @ 58b008d447d6c0ba209050d14861556f9bf03d0c

## Goal

Independently verify T-467's operational evidence artifact at exact SHA
`58b008d447d6c0ba209050d14861556f9bf03d0c` in the disposable checkout. The artifact
is test-only: prove that controlled-stop retry, public installer migration, and
dead/uncertain recovery joins really execute through public entries in disposable
fixtures.

The artifact commit intentionally does not carry the T-467 Result. Read the current
main Task File `E:/Projects/AgentFlow/code/.agentsflower/tasks/T-467-e2e-retry-migration-recovery.md`
for the claims under test; the copy in the artifact checkout is contract text only.

Fixed procedure: inspect the exact commit/diff read-only; run the verbatim scoped
unittest in the artifact checkout; preserve command output, process-fixture cleanup
facts and a concise mechanical validation of the public-entry claims under
`.agentsflower/tasks/.runtime/T-481.evidence/` with `T-481.*` names.

## Read first

- `.agentsflower/tasks/T-467-e2e-retry-migration-recovery.md` (contract under test; Result is in the main folder)
- `.agentsflower/tests/test_e2e_operations.py` (artifact under test)
- `.agentsflower/tools/run_task.py`, `.agentsflower/tools/tick.py`, `.agentsflower/tools/install.py` (public entries)

## Allowed files

- `.agentsflower/tasks/.runtime/T-481.evidence/` (evidence output only; name files `T-481.*`)

## Do not touch

- Git refs, worktrees, branches, product/source files, Task Files other than this task's own Result, state files, ledger rows, remotes, pushes, deployment. Validation is read-only except for `T-481.evidence` and this task's Result.

## Acceptance criteria

- [ ] V-01: [functional] the exact commit is inspectable and changes only `.agentsflower/tests/test_e2e_operations.py`; no product, state, Task File, runtime, remote or deployment change hides in the artifact.
- [ ] V-02: [functional] the verbatim scoped unittest passes in the exact-SHA checkout with nonzero tests; controlled-stop retry, public installer migration and dead/uncertain recovery cases all execute rather than being skipped.
- [ ] V-03: [functional] retry evidence proves the controlled public stop, preserved draft and artifact, normal retry handover, both attempt records and machine-lease release/re-acquisition behavior claimed in the Result.
- [ ] V-04: [functional] migration evidence proves the real public `install.py <project> --update` subprocess on a disposable legacy project with open tasks, byte-preserving ledger/Task Files/project memory/runtime state and post-migration public ledger/gate/status readability.
- [ ] V-05: [functional] recovery evidence proves confirmed-dead versus identity-uncertain workers stay consistent across real machine leases, public `tick.py run --json`, `tick.json`, ledger rows and subsequent public `run_task.py --status`; all supporting output is preserved under `T-481.evidence` and `git diff --check` passes.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_e2e_operations.py` - V-02, V-03, V-04, V-05
- `git diff --check` - V-01, V-05

## Result

<!-- Result lines: keep `evidence:` last on a line, only claimed paths after it;
     every claimed path must sit inside `.agentsflower/tasks/.runtime/T-481.evidence/`
     and be named `T-481.*`. Never put bare `N/N` tokens on an `evidence:` line. -->
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p test_e2e_operations.py` -> pass (3 passed / 0 failed)
- `git diff --check` -> pass (exit 0, no output)
Criteria:
- V-01: pass - the exact SHA is the detached HEAD and inspectable; name-status/diff-tree show only the added operations test file, with no product, state, Task File, runtime, remote or deployment path in the commit. evidence: `.agentsflower/tasks/.runtime/T-481.evidence/T-481.commit-inspection.txt`
- V-02: pass - the verbatim scoped unittest exited 0 after 3 tests with no skips; verbose execution names the controlled-stop retry, public installer migration and dead/uncertain recovery cases, each ok. evidence: `.agentsflower/tasks/.runtime/T-481.evidence/T-481.check-unittest.txt` `.agentsflower/tasks/.runtime/T-481.evidence/T-481.test-cases-verbose.txt`
- V-03: pass - the public stop, preserved draft artifact, normal retry handover, two-attempt history and first-lease release are directly asserted; re-acquisition is exercised by the successful public retry through the launcher's mandatory machine-lease claim path. evidence: `.agentsflower/tasks/.runtime/T-481.evidence/T-481.mechanical-validation.md` `.agentsflower/tasks/.runtime/T-481.evidence/T-481.test-cases-verbose.txt`
- V-04: pass - the real public installer subprocess migrated a disposable legacy project with open tasks; ledger rows, Task Files, project memory and runtime state are byte-compared, and post-migration public ledger/gate/status reads are asserted. evidence: `.agentsflower/tasks/.runtime/T-481.evidence/T-481.mechanical-validation.md` `.agentsflower/tasks/.runtime/T-481.evidence/T-481.test-cases-verbose.txt`
- V-05: pass - confirmed-dead and identity-uncertain workers are distinguished across real leases, public tick JSON, tick.json, ledger rows and public status; supporting output is preserved and both the verbatim and commit-range diff checks exited 0. evidence: `.agentsflower/tasks/.runtime/T-481.evidence/T-481.mechanical-validation.md` `.agentsflower/tasks/.runtime/T-481.evidence/T-481.check-git-diff.txt` `.agentsflower/tasks/.runtime/T-481.evidence/T-481.final-checkout-status.txt`
New defects (outside the task):
- none
Cannot verify, needs:
- none
Proposed memory updates:
- none
