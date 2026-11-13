# T-337: Pool registration write atomicity (F01c part 1, decomposed from T-234)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-232
Independent check: tester
Branch: t-337-pool-write-atomicity
Worktree: E:/Projects/AgentFlow/worktrees/t-337-pool-write-atomicity
Resume: none

## Goal

`register_task_pool` (studio.py ~line 1068) is not write-atomic: Task
Files and `.plan.json` files are written per-iteration inside the
registration loop while `ledger.save` runs once at the end. A mid-batch
error (write failure on item N) leaves orphan Task Files + plan files
on disk with no ledger rows - a half-registered pool.

Additionally, two tasks inside ONE incoming batch that resolve to the
same T-NNN are not detected: the conflict check only compares against
existing files/ledger, so intra-batch duplicates pass and overwrite
each other (observed by T-298's review).

Make the write phase all-or-nothing and detect intra-batch duplicates:
- Prepare every item fully BEFORE any write (the current `prepared`
  list already collects content; keep that shape).
- Detect duplicate resolved IDs inside the incoming batch and refuse
  before any write.
- Write files + plan files only after all preparation and duplicate
  checks pass; on ANY exception during the write loop, delete the
  files created by THIS call and re-raise - no partial pool survives.
- `ledger.save` runs only after every file write succeeded.
- The happy path produces the same files, rows and response shape as
  today (backward compatible).

This child covers the atomicity + intra-batch-duplicate half of F01c;
concurrent-batch minting is sibling T-338.

## Read first

- `.agentsflower/tools/studio.py` `register_task_pool` (~line 1068):
  prepare loop, T-232 conflict-refusal block, per-iteration write
  loop, trailing `ledger.save`
- `.agentsflower/tests/test_studio.py` registration fixtures

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- T-232's existing-ID refusal semantics and its tests.
- The generated Task File format, ledger schema, other tools, remotes.
- Cross-process ID minting / locking (sibling T-338's scope).

## Acceptance criteria

- [ ] B-01: Mid-batch failure (e.g. a write error on item 3 of 5,
  simulated via a monkeypatched `Path.write_text`) -> the exception
  propagates AND no task files, no plan files and no ledger rows are
  left behind; the ledger file is byte-identical to before the call.
- [ ] B-02: Two tasks in ONE batch resolving to the same T-NNN (e.g.
  explicit duplicate `id` fields, or an explicit id colliding with an
  auto-minted one) -> refused with `ok: False` naming the duplicated
  id BEFORE any write; zero files created.
- [ ] B-04: Successful batch behavior unchanged: same generated file
  contents, ledger rows, and response shape for the happy path.
- [ ] B-05: Regression coverage executes the nonzero cases for
  B-01..B-02 (failure injection and duplicate payload fixtures), not
  only happy paths.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
