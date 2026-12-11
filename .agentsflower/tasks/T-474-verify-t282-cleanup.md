# T-474: Verify completed-artifact cleanup (functional tester)

Role: tester
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-282
Independent check: none - independent verifier
Verifies: T-282 @ 7bdfbf8afe0d454643abc97a37acd462f8bee500

## Goal

Independently verify T-282's completed-artifact cleanup at the exact SHA
`7bdfbf8afe0d454643abc97a37acd462f8bee500` on main itself. The artifact is main
commit 7bdfbf8, which carries the six T-282 evidence files; the worktree cleanup
commit 2176f67d9dc0fa14fbf9b584a74655813b5b70a8 was superseded because its
identical evidence content was relocated to main under the endcheck main-folder
rule. Validate the evidence mechanically and probe the resulting read-only
machine state. Never repeat any deletion.

Fixed procedure: (1) read the Result in
`.agentsflower/tasks/T-282-completed-artifact-cleanup.md`; (2) inspect commit
7bdfbf8 and the superseded commit 2176f67, including blob ids, without checking
out or changing either branch; (3) write a small validation driver into
`.agentsflower/tasks/.runtime/T-474.evidence/T-474.validate_cleanup.py`, run it
from the disposable artifact checkout, and preserve its output as
`T-474.validation.json` plus a human-readable log; (4) the driver must parse the
committed inventory, removal-actions and post-validation JSON, compare them with
read-only `git worktree list`, `git branch --list`, `git cat-file`, ledger and
runtime facts, and report every mismatch rather than stopping at the first; (5)
record any expected time-snapshot differences separately, especially the T-282
attempt being running in the original snapshot but now `exited` after recheck,
and disposable tester checkout rows in `git worktree list`.

## Read first

- `.agentsflower/tasks/T-282-completed-artifact-cleanup.md` (contract under test, Result at 7bdfbf8afe0d454643abc97a37acd462f8bee500)
- `.agentsflower/tasks/.runtime/T-282.evidence/T-282.inventory.json`
- `.agentsflower/tasks/.runtime/T-282.evidence/T-282.removal-actions.json`
- `.agentsflower/tasks/.runtime/T-282.evidence/T-282.post-validation.json`
- `.agentsflower/tasks/.runtime/T-282.evidence/T-282.pool-status-after.json`

## Allowed files

- `.agentsflower/tasks/.runtime/T-474.evidence/` (evidence output only; name files `T-474.*`)

## Do not touch

- Git refs, worktrees, branches, runtime deletion, product/source files, remotes, pushes, deployment. Validation is read-only except for `T-474.evidence`.

## Acceptance criteria

- [ ] V-01: [functional] commit 7bdfbf8 contains the six T-282 evidence files plus only orchestrator bookkeeping for T-282; no production/test/doc changes hide in it, and each evidence blob id is identical to the corresponding blob in superseded commit 2176f67.
- [ ] V-02: [functional] the machine-readable inventory covers every worktree, branch and runtime top-level record visible at its snapshot and gives each a keep/remove/update decision; the removal actions JSON has no row missing owner, full preserved SHA, accepted replacement task/commit, command outcome, or error accounting.
- [ ] V-03: [functional] read-only current-state probes agree with the cleanup: every branch/worktree recorded as removed is absent, the preserved and replacement commit objects remain readable, non-disposable survivor worktrees/branches are exactly the evidence's keep set at the artifact snapshot, and disposable tester checkouts are identified separately rather than treated as cleanup failures.
- [ ] V-04: [functional] no active task's evidence directory was removed (the count is unchanged or higher), the artifact-checkout ledger counts match the committed pool-status snapshot, no terminal task has a stale running attempt in the validation, and the only explained running-attempt difference is T-282's own pre-recheck snapshot state.
- [ ] V-05: [functional] the independent validation driver and output are preserved under `T-474.evidence`, and the verbatim Checks pass in the artifact checkout.

## Checks

- `python .agentsflower/tasks/.runtime/T-474.evidence/T-474.validate_cleanup.py`
- `git diff --check`

## Result

<!-- Result lines: keep `evidence:` last on a line, only claimed paths after it;
     every claimed path must sit inside `.agentsflower/tasks/.runtime/T-474.evidence/`
     and be named `T-474.*`. Never put bare `N/N` tokens on an `evidence:` line. -->
