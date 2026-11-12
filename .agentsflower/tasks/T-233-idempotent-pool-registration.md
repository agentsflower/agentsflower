# T-233: Idempotent task-pool registration (F01b)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-232
Independent check: tester
Branch: t-233-idempotent-pool-registration
Worktree: E:/Projects/AgentFlow/worktrees/t-233-idempotent-pool-registration
Resume: none

## Goal

`register_task_pool` in `studio.py` must be idempotent: re-submitting a byte-identical contract set for the same pool returns the same task IDs and leaves existing Task Files, ledger rows and attempt state untouched - no re-created files, no state reset, no new IDs. Distinguish `identical` at contract-content level (Goals/criteria/checks equal), not just title.

## Read first

- `.agentsflower/tools/studio.py` (`register_task_pool`, ledger save site)
- `.agentsflower/tests/test_studio.py` (T-232 pool tests)

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] R-01: Re-registering the identical contract set returns the same IDs; file contents and
  ledger rows are byte-identical before/after.
- [ ] R-02: Idempotent replay does not reset attempt state, Status, or Result of existing tasks.
- [ ] R-03: Non-identical same-ID contracts still refuse atomically (T-232 behavior preserved).
- [ ] R-04: Regression coverage executes nonzero repeat-registration cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: f2969e2703310c3e57fdf9be0df271024f7b726b on t-233-idempotent-pool-registration
Files:
- .agentsflower/tools/studio.py - register_task_pool: the pre-write conflict scan now records which existing T-NNN*.md file matches the incoming contract header (ledger.header domain); an identical replay skips the Task File and plan-file writes, keeps the existing ledger row (Status/Notes/Updated untouched) instead of replacing it, and returns the same IDs with the existing file paths; ledger.save runs only when a row was appended/replaced, so a pure replay leaves tasks.md byte-identical; non-identical same-ID contracts still refuse atomically before any write
- .agentsflower/tests/test_studio.py - test_batch_register_pool_repeat_identical_is_idempotent (pure 2-task replay with appended Result, mutated ledger Status and .runtime attempt file all byte-preserved) and test_batch_register_pool_mixed_replay_registers_only_new (identical + new mixed batch)
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (709 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- R-01: pass - identical re-registration returns 200 with the same registered IDs [T-201, T-202]; test asserts byte-identical before/after contents for every T-* file (Task Files + T-NNN.plan.json) and byte-identical tasks.md (test_studio.py test_batch_register_pool_repeat_identical_is_idempotent)
- R-02: pass - replay preserves an appended "Outcome: completed / Change:" Result block, a ledger Status mutated to "in progress" (row verified still present after the call) and a tasks/.runtime/T-201.json attempt file byte-for-byte
- R-03: pass - test_batch_register_pool_refuses_conflicting_existing_ids stays green: a differing contract for an existing ID is refused with 400 and conflicts=[T-201], no file or ledger write, and a sibling new-ID task in the refused batch is not created
- R-04: pass - two nonzero repeat-registration cases execute: the pure 2-task replay and the mixed identical-T-201 + new-T-203 batch (registers only T-203, T-201 artifacts untouched)
Proposed memory updates:
- .agentsflower/state/known-issues.md - the 2026-10-25 "silent ledger row drop" scenario partially self-heals now: an identical Task File with a missing ledger row is re-registered by appending the row while leaving the file untouched (still worth watching for recurrence)
