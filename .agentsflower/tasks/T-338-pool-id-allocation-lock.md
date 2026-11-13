# T-338: Pool ID allocation serialization (F01c part 2, decomposed from T-234)

Role: developer
Tool: devin
Model: swe-2-max
Stage: 10
Depends on: T-337
Independent check: tester
Branch: t-338-pool-id-allocation-lock
Worktree: E:/Projects/AgentFlow/worktrees/t-338-pool-id-allocation-lock
Resume: none

## Goal

`register_task_pool` (studio.py ~line 1068) computes `next_num` once at
entry. Two overlapping registrations (two Studio sessions, a Studio call
plus a `synthesize_tasks` API post, or two processes) can both compute
the same `next_num` and mint the same T-NNN for different tasks -
duplicate IDs, overwritten Task Files and a divergent ledger.

Serialize the ID-mint + write region across processes using the
codebase's existing cross-process lock primitive: machine_capacity.py
lines ~143-185 implements `registry.lock` via `msvcrt.locking`
(Windows) / `fcntl.flock` (POSIX) around an opened lock file - reuse
that same mechanism (extract or mirror it) with a lock file under the
flow root (e.g. `.agentsflower/tasks/.register.lock`).

The locked region covers `_next_task_number` computation, ID
assignment, the T-232/T-337 conflict checks, the file writes and
`ledger.save` - the entire mint-check-write sequence. A second caller
blocks on the lock, then re-reads fresh state inside it (so it mints
non-colliding IDs); a non-blocking alternative that refuses instead of
waiting is acceptable ONLY if documented in the Result with the
reason. The lock must be released on every exit path (use try/finally
or a context manager).

Test mechanism, pinned: drive the collision without real process
spawning - run `register_task_pool` on one thread while a second
call's `_next_task_number` is monkeypatched/barriered to interleave
between the first call's mint and its write, or run two threads racing
the same flow root; either way show pre-fix duplicate minting and
post-fix serialization on the SAME fixture. Also prove the lock is
released after an induced mid-write failure (a third call registers
fine afterwards).

This child covers only the concurrent-mint half of F01c; write-phase
atomicity and intra-batch duplicates are sibling T-337 (which lands
first - build on its code shape).

## Read first

- `.agentsflower/tools/studio.py` `register_task_pool` (~line 1068) and
  any existing write-serialization primitive in the same file (the
  serialized-writes mechanism, lock helpers, file-lock usage)
- `.agentsflower/tests/test_studio.py` registration fixtures

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- T-232 refusal semantics, T-337's atomicity/duplicate work (build on
  it, don't restructure it), the generated Task File format, ledger
  schema, other tools, remotes.

## Acceptance criteria

- [ ] B-03a: Two overlapping `register_task_pool` calls cannot mint the
  same ID: demonstrated via a real concurrent or interleaved-execution
  fixture (two threads/processes, or a second call injected between
  the first call's mint and its write) - the second call gets distinct
  IDs or a refusal, never a duplicate.
- [ ] B-03b: The lock is released on all exit paths (exception, early
  refusal) - a crashed or refused call never wedges future
  registrations (prove by registering after an induced failure).
- [ ] B-04: Successful single-call behavior unchanged: same generated
  file contents, ledger rows, and response shape.
- [ ] B-05: Regression coverage executes the concurrent/interleaved
  case and the post-failure re-registration case, not only happy
  paths.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
