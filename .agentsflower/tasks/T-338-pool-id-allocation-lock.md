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

- [ ] B-03: Two overlapping `register_task_pool` calls cannot mint the
  same ID: demonstrated via a real concurrent or interleaved-execution
  fixture (two threads/processes, or a second call injected between
  the first call's mint and its write) - the second call gets distinct
  IDs or a refusal, never a duplicate.
- [ ] B-06: The lock is released on all exit paths (exception, early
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
Outcome: completed
Change: 330dd8578fbd1ff90f7ad5358f2bcad84f94265b on t-338-pool-id-allocation-lock
Files:
- .agentsflower/tools/studio.py - added `_registration_lock(flow_root)`: cross-process lock on `.agentsflower/tasks/.runtime/register.lock` mirroring machine_capacity._locked (msvcrt.locking retry loop on Windows, fcntl.flock on POSIX, release in finally). `register_task_pool` is now a thin wrapper that holds the lock and delegates to `_register_task_pool_locked`, which runs the entire mint-check-write sequence unchanged: `_next_task_number`, ID assignment, T-232/T-337 conflict checks, file writes and `ledger.save`. Lock file placed under `tasks/.runtime/` (gitignored) instead of `tasks/.register.lock` so real projects do not gain an untracked file.
- .agentsflower/tests/test_studio.py - added `test_register_pool_serializes_concurrent_mint` (same two-thread fixture with a barrier on the first task-file write: lock bypassed -> both calls mint the same number and leave two `T-NNN-*.md` files plus a divergent ledger; lock active -> serialized, second caller re-mints a distinct fresh ID) and `test_register_pool_releases_lock_after_failure_and_refusal` (registration succeeds after an induced mid-write OSError and again after a conflict refusal). One existing test's `runtime_dir.mkdir()` gained `exist_ok=True` because registration now legitimately creates `.runtime` for the lock file.
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (169 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> pass (902 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- B-03: pass - two racing `register_task_pool` threads on one fixture with a barrier forcing both past the conflict check before either writes: with the lock patched out both mint T-001 and produce two Task Files; with the lock they mint distinct IDs T-002/T-003 and both register. `.agentsflower/tests/test_studio.py` `test_register_pool_serializes_concurrent_mint`.
- B-06: pass - after an induced mid-write `OSError` inside the locked region the next call registers fine, and after a conflict refusal the next call also registers fine; release is via the context manager's finally on every exit path. `.agentsflower/tests/test_studio.py` `test_register_pool_releases_lock_after_failure_and_refusal`.
- B-04: pass - single-call behavior unchanged: `register_task_pool` returns the same response shape, writes the same Task File/plan contents and ledger rows; the locked body is the previous code path verbatim. Existing registration tests (idempotent repeat, rollback, duplicate/explicit-ID refusal, API endpoint) all pass unchanged except the `exist_ok` adaptation above.
- B-05: pass - the new tests execute the interleaved concurrent case, the lock-disabled collision control on the same fixture, and the post-failure re-registration case, not only happy paths.
Found, not fixed:
- `synthesize_tasks_from_chat` still computes a speculative `_next_task_number` outside the lock for draft stage topology; it only seeds display numbering - the real mint happens inside `register_task_pool` under the lock.
- `ledger._write_atomic` writes a shared `tasks.md.tmp` name, so two concurrent savers outside the registration path can collide on Windows (observed as raised FileNotFoundError/PermissionError in the lock-disabled race phase; the lock now serializes this path's writers).
Proposed memory updates:
- known-issues candidate: `ledger._write_atomic` shared temp-name collision under concurrent writers on Windows; mitigated for pool registration by the T-338 lock, still open for other concurrent `ledger.save` callers.
