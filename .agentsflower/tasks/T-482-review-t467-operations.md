# T-482: Review operational-path evidence (review tester)

Role: tester
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-467
Independent check: none - independent reviewer
Verifies: T-467 @ 58b008d447d6c0ba209050d14861556f9bf03d0c

## Goal

Review-only verification of T-467's operational evidence artifact at exact SHA
`58b008d447d6c0ba209050d14861556f9bf03d0c` in the disposable checkout. Assess scope,
soundness, evidence-map accuracy, discrimination and boundary honesty by checklist.
Do not modify the checked artifact or product state.

The artifact commit intentionally does not carry the T-467 Result. Read the current
main Task File `E:/Projects/AgentFlow/code/.agentsflower/tasks/T-467-e2e-retry-migration-recovery.md`
for the claims under test; the copy in the artifact checkout is contract text only.
Report `fail` only for a concrete contradiction you can cite, or `partial` with the
specific gap.

## Read first

- `.agentsflower/tasks/T-467-e2e-retry-migration-recovery.md` (contract under test; Result is in the main folder)
- `.agentsflower/tests/test_e2e_operations.py` (artifact under review)
- `.agentsflower/tests/test_scenarios.py`, `.agentsflower/tests/test_run_task.py`, `.agentsflower/tests/test_tick.py`, `.agentsflower/tests/test_worker_watchdog.py`, `.agentsflower/tests/test_install.py` (pre-existing evidence inventory)

## Allowed files

- `.agentsflower/tasks/.runtime/T-482.evidence/` (evidence output only; name files `T-482.*`)

## Do not touch

- Git refs, worktrees, branches, product/source files, Task Files other than this task's own Result, state files, ledger rows, remotes, pushes, deployment. Review is read-only except for `T-482.evidence` and this task's Result.

## Acceptance criteria

- [ ] R-01: [review] the exact commit changes only `.agentsflower/tests/test_e2e_operations.py`; the diff has no product, state, Task File, runtime, remote or deployment side effects and matches the single Allowed file.
- [ ] R-02: [review] the Result's operational evidence map is accurate: cited pre-existing retry, migration and recovery tests exist and prove the claimed segments, public-entry evidence is distinguished from direct implementation-level evidence, and the three remaining joins were genuinely absent before this artifact.
- [ ] R-03: [review] the controlled-stop retry coverage is discriminating: it uses public stop/relaunch entries, preserves the draft artifact and attempt history, checks handover and lease behavior, and would fail if retry simply restarted cleanly or lost recovery metadata.
- [ ] R-04: [review] the migration coverage is discriminating: the migration act is the real public installer CLI rather than an in-process helper, the fixture carries open tasks and project-owned memory, byte preservation and post-migration public ledger/gate/status operability are asserted.
- [ ] R-05: [review] the recovery coverage is discriminating and safe: confirmed-dead and identity-uncertain process fixtures are controlled and cleaned up, public tick/status/ledger/lease observations are joined, the workspace migration and live-provider boundaries are honestly unclaimed, and scoped unittest plus `git diff --check` are clean in the exact-SHA checkout modulo precisely identified environmental flakes.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_e2e_operations.py` - R-03, R-04, R-05
- `git diff --check` - R-01, R-05

## Result

<!-- Result lines: keep `evidence:` last on a line, only claimed paths after it;
     every claimed path must sit inside `.agentsflower/tasks/.runtime/T-482.evidence/`
     and be named `T-482.*`. Never put bare `N/N` tokens on an `evidence:` line. -->
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p test_e2e_operations.py` -> pass (3 passed / 0 failed)
- `git diff --check` -> pass (exit 0, no output)
Criteria:
- R-01: pass - the disposable checkout HEAD is exactly 58b008d447d6c0ba209050d14861556f9bf03d0c; the exact commit names only `.agentsflower/tests/test_e2e_operations.py` as one added 318-line test file, with no product, state, Task File, runtime, remote or deployment path in the diff, and both the mandated working-tree check and the additional commit-range whitespace check are clean evidence: .agentsflower/tasks/.runtime/T-482.evidence/T-482.scope.txt .agentsflower/tasks/.runtime/T-482.evidence/T-482.check-diff.txt .agentsflower/tasks/.runtime/T-482.evidence/T-482.commit-diff-check.txt
- R-02: pass - every cited pre-existing test exists at the claimed line; the map accurately separates public-entry retry/migration/recovery proofs from direct implementation-level tick evidence, and the three joins were genuinely absent before this artifact: stop proofs did not continue into a normal automated retry, migration proofs used in-process install.install rather than a real public installer migration of an open-task legacy project, and the only earlier public tick JSON uses were dry-run approval checks rather than acting recovery evidence joined to leases/status/ledger evidence: .agentsflower/tasks/.runtime/T-482.evidence/T-482.evidence-map.txt .agentsflower/tasks/.runtime/T-482.evidence/T-482.t467-result-excerpts.txt
- R-03: pass - the controlled-stop test uses public run_task.py stop and normal relaunch entries, requires the partial draft before stopping, asserts recovery capture plus byte-preserved draft content, verifies machine-lease visibility and release, requires exactly attempts 1 then 2 as error/stopped then exited/completed, and checks the stopped/1-modified handover; a clean restart that loses the draft or recovery metadata would fail these assertions evidence: .agentsflower/tasks/.runtime/T-482.evidence/T-482.static-review.txt .agentsflower/tasks/.runtime/T-482.evidence/T-482.artifact-excerpts.txt .agentsflower/tasks/.runtime/T-482.evidence/T-482.check-unittest.txt
- R-04: pass - the migration test invokes the real public `install.py <project> --update` CLI as a subprocess, seeds in-progress and ready open ledger rows with two Task Files plus project-owned memory/runtime/runbook content, asserts the required project-owned files byte-for-byte after migration, and proves post-migration public ledger.py, gate.py and run_task.py --status operability evidence: .agentsflower/tasks/.runtime/T-482.evidence/T-482.static-review.txt .agentsflower/tasks/.runtime/T-482.evidence/T-482.artifact-excerpts.txt .agentsflower/tasks/.runtime/T-482.evidence/T-482.check-unittest.txt
- R-05: pass - the recovery fixture starts and reaps a confirmed-dead process, keeps a mismatched-identity live process under registered cleanup, joins real machine leases with public tick.py run --json, tick.json, runtime state, ledger rows and subsequent public --status output, and the T-467 Result honestly leaves workspace legacy migration and live-provider behavior unclaimed; the scoped unittest command passed 3 tests with no flake and `git diff --check` exited cleanly in the exact-SHA checkout evidence: .agentsflower/tasks/.runtime/T-482.evidence/T-482.static-review.txt .agentsflower/tasks/.runtime/T-482.evidence/T-482.t467-result-excerpts.txt .agentsflower/tasks/.runtime/T-482.evidence/T-482.check-unittest.txt .agentsflower/tasks/.runtime/T-482.evidence/T-482.check-diff.txt
New defects (outside the task):
- none found
Cannot verify, needs:
- none
Proposed memory updates:
- none
