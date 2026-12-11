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
