# T-483: Close lifecycle public-ledger evidence gap

Role: developer
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-483-lifecycle-public-ledger-evidence
Worktree: E:/Projects/AgentFlow/worktrees/t-483-lifecycle-public-ledger-evidence
Resume: c3230e533e09b5fd65f96691975ec8692903b832

## Goal

T-466 was rejected solely on review tester T-480's R-03 partial finding against
artifact `c3230e533e09b5fd65f96691975ec8692903b832`: the Studio inception test
proves ledger readiness only by direct `tasks.md` substring reads, while the
review contract requires readiness evidence through a public gate/preflight/ledger
interface. T-479 found the artifact otherwise functionally sound and T-480's other
review criteria passed.

Move this task's new branch onto the preserved artifact commit
`c3230e533e09b5fd65f96691975ec8692903b832` (reset the launcher-created branch to
that exact commit, clean tree), then make the smallest test-only repair in
`.agentsflower/tests/test_e2e_lifecycle.py`: prove the Studio-produced task's
ledger readiness through a real public interface subprocess, preferably
`ledger.py show T-001` with row-bound cell parsing or an equivalent public
preflight/ledger command. Direct file reads may remain fixture setup or internal
cross-checks only; they must not be the public evidence. Preserve the existing
positive/negative Studio -> route.py -> launch-admission join and all explicit
simulated TypeSafe/devin boundary labeling. Do not patch product code.

## Read first

- `.agentsflower/tasks/T-466-e2e-lifecycle-user-path.md` (original contract and Result)
- `.agentsflower/tasks/T-479-verify-t466-lifecycle.md` (functional pass evidence)
- `.agentsflower/tasks/T-480-review-t466-lifecycle.md` (R-03 partial finding)
- `.agentsflower/tests/test_e2e_lifecycle.py` (preserved artifact test)
- `.agentsflower/tools/ledger.py` and `.agentsflower/tools/gate.py` (public interfaces)

## Allowed files

- `.agentsflower/tests/test_e2e_lifecycle.py`

## Do not touch

- Product code, other test files, state files, ledger rows, remotes, pushes, deployment.
- `CHANGELOG.md`, `.agentsflower/VERSION`, `.agentsflower/state/decisions.md` - Stage-10 release bookkeeping is centralized in T-376.

## Port

PORT=8933

## Acceptance criteria

- [ ] L-01: The Result inventories the exact existing tests that already prove the downstream worker launch -> verify -> acceptance path through public entries, and names any remaining gap precisely.
- [ ] L-02: Regression coverage exercises a Studio public API or UI-facing HTTP task-inception path in a disposable fixture and proves the produced Task File exists and is parseable; direct file writes are fixture setup only, never counted as the Studio step.
- [ ] L-03: The Studio inception evidence proves ledger readiness through a real public interface subprocess with row-bound status parsing (not a bare substring/direct-file check); `gate.py task` parseability evidence remains separate.
- [ ] L-04: Regression coverage invokes `route.py` as a public CLI on that contract and verifies the persisted assessment/requirements-hash binding used by launch admission; any simulated TypeSafe boundary is explicitly labeled and never represented as a live-provider result.
- [ ] L-05: Regression coverage joins the produced contract to public preflight/launch-admission behavior, and `.agentsflower/tests/test_e2e_lifecycle.py` executes nonzero discriminating cases that fail if a required public step is bypassed.
- [ ] L-06: Every defect or unproven external boundary is reported separately in the Result with reproduction evidence and a proposed seed; no product code is patched in this task.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_e2e_lifecycle.py` - L-02, L-03, L-04, L-05
- `python -m unittest discover -s .agentsflower/tests` - L-01, L-05, L-06
- `git diff --check` - hygiene

## Result
