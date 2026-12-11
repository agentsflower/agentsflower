# T-466: Public lifecycle evidence join (F24a lifecycle, decomposed from T-283)

Role: developer
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-282, T-266
Independent check: tester
Branch: t-466-e2e-lifecycle-user-path
Worktree: E:/Projects/AgentFlow/worktrees/t-466-e2e-lifecycle-user-path
Resume: none

## Goal

Close the missing lifecycle evidence join without duplicating accepted coverage: reuse the existing disposable lifecycle/gate scenarios for the downstream worker->verify->accept path, and add only the missing public Studio/task-inception -> Task File -> Jev assessment -> launch-admission segment. Every external provider boundary must be labeled honestly. Defects found become precise seed proposals in the Result, not silent patches.

## Read first

- `.agentsflower/tests/test_scenarios.py` (existing disposable launch -> verify -> accept lifecycle proof)
- `.agentsflower/tests/test_done_gate.py` and `.agentsflower/tests/test_accept.py` (Tester/review/gate/acceptance coverage)
- `.agentsflower/tests/test_studio.py` (Studio API helpers and public endpoints)
- `.agentsflower/tests/test_route.py` and `.agentsflower/tests/test_endcheck.py` (routing/fixture boundaries)
- `.agentsflower/tools/studio.py`, `.agentsflower/tools/route.py`, `.agentsflower/tools/run_task.py` (public entries)
- `.agentsflower/docs/stage10-functional-repair-brief.md` (F24a)

## Allowed files

- `.agentsflower/tests/test_e2e_lifecycle.py`

## Do not touch

- Product code, other test files, state files, ledger rows, remotes, pushes, deployment.
- `CHANGELOG.md`, `.agentsflower/VERSION`, `.agentsflower/state/decisions.md` - Stage-10 release bookkeeping is centralized in T-376.

## Port

PORT=8933

## Acceptance criteria

- [ ] L-01: The Result inventories the exact existing tests that already prove the downstream worker launch -> verify -> acceptance path through public entries, and names any remaining gap precisely.
- [ ] L-02: New regression coverage exercises a Studio public API or UI-facing HTTP task-inception path in a disposable fixture and proves the produced Task File exists and is parseable; direct file writes are fixture setup only, never counted as the Studio step.
- [ ] L-03: New regression coverage invokes `route.py` as a public CLI on that contract and verifies the persisted assessment/requirements-hash binding used by launch admission; any simulated TypeSafe boundary is explicitly labeled and never represented as a live-provider result.
- [ ] L-04: New regression coverage joins the produced contract to public preflight/launch-admission behavior, and `.agentsflower/tests/test_e2e_lifecycle.py` executes nonzero discriminating cases that fail if a required public step is bypassed.
- [ ] L-05: Every defect or unproven external boundary is reported separately in the Result with reproduction evidence and a proposed seed; no product code is patched in this task.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_e2e_lifecycle.py` - L-02, L-03, L-04
- `python -m unittest discover -s .agentsflower/tests` - L-01, L-04, L-05
- `git diff --check` - hygiene

## Result
