# T-234: Task-pool batch consistency (F01c)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-232
Independent check: tester
Branch: t-234-task-pool-batch-consistency
Worktree: E:/Projects/AgentFlow/worktrees/t-234-task-pool-batch-consistency
Resume: none

## Goal

`register_task_pool` is not atomic or collision-safe: Task Files and
`.plan.json` files are written per-iteration INSIDE the registration loop
while `ledger.save` runs once at the end. A mid-batch error (bad payload
field, write failure) leaves orphan Task Files + plan files on disk with
no ledger rows - a half-registered pool. And `next_num` is computed once
at entry, so two concurrent batches can mint the same T-NNN for different
tasks - duplicate IDs and a divergent ledger.

Make registration atomic and consistent: a mid-batch failure leaves NO
partial pool (no orphan task/plan files, no ledger divergence) - either
prepare-then-write so failures happen before any write, or clean up
created files on failure. Duplicate IDs inside one incoming batch must be
detected and refused (the T-298 review already observed intra-batch
duplicates pass the check and overwrite each other). Concurrent batches
must not mint the same ID (serialize the next_num + write region).

## Read first

- `.agentsflower/tools/studio.py` `register_task_pool` (~line 1066):
  next_num computation, per-iteration file writes, single trailing
  ledger.save; the T-232 conflict-refusal block it builds on
- `.agentsflower/tests/test_studio.py` for registration fixtures

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- T-232's existing-ID refusal semantics and its tests.
- The generated Task File format, ledger schema, other tools, remotes.

## Acceptance criteria

- [ ] B-01: Mid-batch failure (e.g. malformed field on item 3 of 5) ->
  refusal with NO task files, NO plan files and NO ledger rows left
  behind; ledger file byte-identical to before.
- [ ] B-02: Two tasks in ONE batch resolving to the same T-NNN -> refused
  before any write (explicit intra-batch duplicate detection).
- [ ] B-03: Two overlapping registrations cannot mint the same ID (the
  next_num + write region is serialized or re-checked under a lock).
- [ ] B-04: Successful batch behavior unchanged: same files, rows, and
  response shape for the happy path.
- [ ] B-05: Regression coverage executes nonzero cases for B-01..B-03.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
