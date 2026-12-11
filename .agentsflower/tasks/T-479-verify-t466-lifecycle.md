# T-479: Verify public lifecycle evidence join (functional tester)

Role: tester
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-466
Independent check: none - independent verifier
Verifies: T-466 @ c3230e533e09b5fd65f96691975ec8692903b832

## Goal

Independently verify T-466's lifecycle evidence artifact at exact SHA
`c3230e533e09b5fd65f96691975ec8692903b832` in the disposable checkout. The artifact
is test-only: prove that the Studio -> Task File -> public route.py -> public launch
admission join really executes, with TypeSafe/Jev and devin explicitly simulated and
never represented as live-provider evidence.

The artifact commit intentionally does not carry the T-466 Result. Read the current
main Task File `E:/Projects/AgentFlow/code/.agentsflower/tasks/T-466-e2e-lifecycle-user-path.md`
for the claims under test; the copy in the artifact checkout is contract text only.

Fixed procedure: inspect the exact commit/diff read-only; run the verbatim scoped
unittest in the artifact checkout; preserve command output, environment facts and a
concise mechanical validation of the public-entry/simulated-boundary claims under
`.agentsflower/tasks/.runtime/T-479.evidence/` with `T-479.*` names.

## Read first

- `.agentsflower/tasks/T-466-e2e-lifecycle-user-path.md` (contract under test; Result is in the main folder)
- `.agentsflower/tests/test_e2e_lifecycle.py` (artifact under test)
- `.agentsflower/tools/studio.py`, `.agentsflower/tools/route.py`, `.agentsflower/tools/run_task.py` (public entries)

## Allowed files

- `.agentsflower/tasks/.runtime/T-479.evidence/` (evidence output only; name files `T-479.*`)

## Do not touch

- Git refs, worktrees, branches, product/source files, Task Files other than this task's own Result, state files, ledger rows, remotes, pushes, deployment. Validation is read-only except for `T-479.evidence` and this task's Result.

## Acceptance criteria

- [ ] V-01: [functional] the exact commit is inspectable and changes only `.agentsflower/tests/test_e2e_lifecycle.py`; no product, state, Task File, runtime, remote or deployment change hides in the artifact.
- [ ] V-02: [functional] the verbatim scoped unittest passes in the exact-SHA checkout with nonzero tests; Studio HTTP inception, public route.py invocation and public run_task.py admission cases really execute rather than being skipped.
- [ ] V-03: [functional] the executed evidence supports the claimed join: a parseable Studio-produced Task File is routed through the public CLI, its requirements-hash binding is persisted, missing/stale assessment refuses launch before spawning, and the restored valid assessment admits a clearly fake devin boundary with matching admission metadata.
- [ ] V-04: [functional] TypeSafe/Jev and devin/provider behavior are explicitly simulated in the evidence; no live-provider result is claimed, and any unproven external boundary or product defect is classified separately with the developer's seed claim checked for honesty.
- [ ] V-05: [functional] all supporting output and classification are preserved under `T-479.evidence`, and `git diff --check` passes in the artifact checkout.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_e2e_lifecycle.py` - V-02, V-03, V-04
- `git diff --check` - V-01, V-05

## Result

<!-- Result lines: keep `evidence:` last on a line, only claimed paths after it;
     every claimed path must sit inside `.agentsflower/tasks/.runtime/T-479.evidence/`
     and be named `T-479.*`. Never put bare `N/N` tokens on an `evidence:` line. -->
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p test_e2e_lifecycle.py` -> pass (2 passed / 0 failed; no skipped tests)
- `git diff --check` -> pass (exit 0)
Criteria:
- V-01: pass - HEAD exactly matched c3230e533e09b5fd65f96691975ec8692903b832 in the disposable checkout; the commit adds only `.agentsflower/tests/test_e2e_lifecycle.py` (408 lines), with no product, state, Task File, runtime, remote, or deployment change in the diff, and the supplemental committed-diff whitespace check also exited 0 evidence: .agentsflower/tasks/.runtime/T-479.evidence/T-479.commit-inspection.txt .agentsflower/tasks/.runtime/T-479.evidence/T-479.commit-diff.txt
- V-02: pass - the verbatim scoped unittest exited 0 after two tests with OK and no skipped marker; loopback HTTP POSTs hit both Studio inception endpoints in both tests, while mechanical source validation confirms the public route.py and run_task.py subprocess admission cases really execute evidence: .agentsflower/tasks/.runtime/T-479.evidence/T-479.unittest.txt .agentsflower/tasks/.runtime/T-479.evidence/T-479.mechanical-validation.txt .agentsflower/tasks/.runtime/T-479.evidence/T-479.environment.txt
- V-03: pass - the executed test proves exactly one Studio-HTTP-generated Task File, gate parses its criteria/checks/requirementsHash, public route.py persists a schemaVersion-1 Jev record bound to that hash, missing and mutated-stale assessments refuse before runtime-attempt creation or spawn, and the restored valid assessment admits one Jev-sourced fake-devin launch with matching hash, request id, tool, model, effort, tier, and zero deviation evidence: .agentsflower/tasks/.runtime/T-479.evidence/T-479.mechanical-validation.txt .agentsflower/tasks/.runtime/T-479.evidence/T-479.unittest.txt
- V-04: pass - the module, tests, constants, and fake executable explicitly label TypeSafe/Jev and devin as simulations; no live TypeSafe host or live-provider result is claimed, live external boundaries are classified separately as still unproven, and the POSIX Worktree seed claim is statically corroborated as honest rather than hidden or patched evidence: .agentsflower/tasks/.runtime/T-479.evidence/T-479.classification.txt .agentsflower/tasks/.runtime/T-479.evidence/T-479.mechanical-validation.txt
- V-05: pass - command output, environment facts, commit inspection, mechanical validation, boundary classification, final checkout status, and an evidence manifest are preserved in correctly named files under the required evidence directory; the final checkout status is clean apart from the ignored evidence directory and `git diff --check` exited 0 evidence: .agentsflower/tasks/.runtime/T-479.evidence/T-479.evidence-manifest.txt .agentsflower/tasks/.runtime/T-479.evidence/T-479.final-worktree-status.txt .agentsflower/tasks/.runtime/T-479.evidence/T-479.git-diff-check.txt
New defects (outside the task):
- none observed
Cannot verify, needs:
- none
Proposed memory updates:
- none
