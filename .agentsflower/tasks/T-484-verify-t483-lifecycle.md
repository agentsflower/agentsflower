# T-484: Verify lifecycle public-ledger evidence repair (functional tester)

Role: tester
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-483
Independent check: none - independent verifier
Verifies: T-483 @ fb1aa15557cef9696705110422c144aeb50994ac

## Goal

Independently verify T-483's lifecycle evidence repair artifact at exact SHA
`fb1aa15557cef9696705110422c144aeb50994ac` in the disposable checkout. The
artifact is test-only and resumes the preserved T-466 artifact: prove that the
Studio -> Task File -> public route.py -> public launch admission join really
executes, and that ledger readiness is now proven through a real public ledger
interface rather than direct `tasks.md` substring inspection. TypeSafe/Jev and
devin must remain explicitly simulated and never represented as live-provider
evidence.

The artifact commit intentionally does not carry the T-483 Result. Read the current
main Task File `E:/Projects/AgentFlow/code/.agentsflower/tasks/T-483-lifecycle-public-ledger-evidence.md`
for the claims under test; the copy in the artifact checkout is contract text only.

Fixed procedure: inspect the exact commit and the resumed branch diff read-only;
run the verbatim scoped unittest in the artifact checkout; preserve command output,
environment facts and a concise mechanical validation of the public-entry,
public-ledger and simulated-boundary claims under
`.agentsflower/tasks/.runtime/T-484.evidence/` with `T-484.*` names.

## Read first

- `.agentsflower/tasks/T-483-lifecycle-public-ledger-evidence.md` (contract under test; Result is in the main folder)
- `.agentsflower/tasks/T-480-review-t466-lifecycle.md` (R-03 finding being repaired)
- `.agentsflower/tests/test_e2e_lifecycle.py` (artifact under test)
- `.agentsflower/tools/studio.py`, `.agentsflower/tools/route.py`, `.agentsflower/tools/run_task.py`, `.agentsflower/tools/ledger.py` (public entries)

## Allowed files

- `.agentsflower/tasks/.runtime/T-484.evidence/` (evidence output only; name files `T-484.*`)

## Do not touch

- Git refs, worktrees, branches, product/source files, Task Files other than this task's own Result, state files, ledger rows, remotes, pushes, deployment. Validation is read-only except for `T-484.evidence` and this task's Result.

## Acceptance criteria

- [ ] V-01: [functional] the exact commit is inspectable; its incremental diff changes only `.agentsflower/tests/test_e2e_lifecycle.py`, and the combined resumed branch contribution remains test-only with no product, state, Task File, runtime, remote or deployment change hidden in the artifact.
- [ ] V-02: [functional] the verbatim scoped unittest passes in the exact-SHA checkout with nonzero tests; Studio HTTP inception, public ledger inspection, public route.py invocation and public run_task.py admission cases really execute rather than being skipped.
- [ ] V-03: [functional] the executed evidence supports the claimed join: a parseable Studio-produced Task File is routed through the public CLI, its requirements-hash binding is persisted, missing/stale assessment refuses launch before spawning, and the restored valid assessment admits a clearly fake devin boundary with matching admission metadata.
- [ ] V-04: [functional] the ledger-readiness evidence is genuinely public and discriminating: `ledger.py show` or an equivalent public interface runs as a subprocess, exactly-one-row and row-bound cell parsing are enforced, the task id is matched, and the same row's Status cell is required to be `ready`; direct file reads are not the public evidence.
- [ ] V-05: [functional] TypeSafe/Jev and devin/provider behavior are explicitly simulated in the evidence; no live-provider result is claimed, unproven external boundaries and the known POSIX Worktree defect are classified separately with honest seed claims, and all supporting output plus `git diff --check` evidence is preserved under `T-484.evidence`.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_e2e_lifecycle.py` - V-02, V-03, V-04, V-05
- `git diff --check` - V-01, V-05

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p test_e2e_lifecycle.py` -> pass (2 passed / 0 failed)
- `git diff --check` -> pass (no whitespace errors)
Criteria:
- V-01: pass - the disposable checkout is detached at exact commit fb1aa15557cef9696705110422c144aeb50994ac; the object is inspectable, its parent is exactly c3230e533e09b5fd65f96691975ec8692903b832, the incremental diff changes only `.agentsflower/tests/test_e2e_lifecycle.py` (14 insertions, 3 deletions), and the combined 86258742a00d1d356db25c1d4efc4fb9339548e8..fb1aa15557cef9696705110422c144aeb50994ac contribution adds only that same test file (419 lines), with forbidden-path scan result 0 and no product, state, Task File, runtime, remote or deployment change evidence: .agentsflower/tasks/.runtime/T-484.evidence/T-484.commit-scope.txt .agentsflower/tasks/.runtime/T-484.evidence/T-484.environment.txt
- V-02: pass - the verbatim scoped unittest exited 0 after `Ran 2 tests` and `OK`; the supplementary verbose run names both test methods as `ok`, shows real loopback HTTP 200 POSTs to `/api/task/synthesize` and `/api/task/pool/register` in each fixture, and records no skips, so Studio inception, public ledger inspection, public route.py invocation and public run_task.py admission cases execute evidence: .agentsflower/tasks/.runtime/T-484.evidence/T-484.check-unittest.txt .agentsflower/tasks/.runtime/T-484.evidence/T-484.check-unittest-verbose.txt
- V-03: pass - the executed join is discriminating: Studio HTTP produces exactly one parseable contract, public route.py `--apply` persists a `jev` assessment with the simulated request id and matching requirementsHash, missing and hash-mutated assessments refuse launch before the runtime-attempt file exists, and the restored valid assessment admits the explicitly fake devin executable with matching source/hash/request/tool/model/effort/tier metadata, no deviation, and successful fake probe metadata evidence: .agentsflower/tasks/.runtime/T-484.evidence/T-484.mechanical-validation.txt .agentsflower/tasks/.runtime/T-484.evidence/T-484.check-unittest-verbose.txt
- V-04: pass - ledger readiness evidence is genuinely public and row-bound: the test invokes `ledger.py show T-001` through a subprocess, requires exactly one nonblank row, splits that row into the ten ledger cells, verifies the row ID is the same task id, and requires that same row's Status cell to be exactly `ready`; no `tasks.md` substring or direct ledger file read remains in the artifact test evidence: .agentsflower/tasks/.runtime/T-484.evidence/T-484.mechanical-validation.txt .agentsflower/tasks/.runtime/T-484.evidence/T-484.commit-scope.txt
- V-05: pass - TypeSafe/Jev and devin/provider behavior are explicitly local simulations with no live-provider result claimed; the live TypeSafe/Jev boundary, live devin boundary and known POSIX Worktree defect are classified separately with honest seed claims, the POSIX reproduction escapes the intended sibling layout as reported, and command output, environment facts, mechanical validation, seed review and `git diff --check` output are preserved under the evidence folder evidence: .agentsflower/tasks/.runtime/T-484.evidence/T-484.seed-claim-review.txt .agentsflower/tasks/.runtime/T-484.evidence/T-484.mechanical-validation.txt .agentsflower/tasks/.runtime/T-484.evidence/T-484.check-git-diff-check.txt
New defects (outside the task):
- none observed
Cannot verify, needs:
- none
Proposed memory updates:
- none
