# T-429: Review pool ID allocation lock (review tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-338
Independent check: none
Branch: t-429-review-t338
Worktree: E:/Projects/AgentFlow/worktrees/t-429-review-t338
Resume: none
Verifies: T-338 @ 330dd8578fbd1ff90f7ad5358f2bcad84f94265b

## Goal

Independently review T-338 artifact 330dd8578fbd1ff90f7ad5358f2bcad84f94265b: the lock actually covers the whole mint-check-write sequence (no window where a second caller reads stale state); the lock implementation is correct on both platforms (msvcrt retry loop, fcntl flock, release in finally); the lock file location cannot leak into real projects or git; no behavior change outside serialization. Read the diff and code yourself.

## Read first

- `.agentsflower/tasks/T-338-pool-id-allocation-lock.md` (contract under test, Result at 330dd8578fbd1ff90f7ad5358f2bcad84f94265b)
- `.agentsflower/tools/studio.py` (_registration_lock, register_task_pool, _register_task_pool_locked)
- `.agentsflower/tools/machine_capacity.py` (_locked - the mirrored lock shape)
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/tasks/.runtime/T-429.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of 330dd8578fbd1ff90f7ad5358f2bcad84f94265b)

## Acceptance criteria

- R-01: [review] lock coverage: every path that reads _next_task_number or writes task/plan/ledger state runs under the lock - enumerate the call sites inside _register_task_pool_locked yourself
- R-02: [review] lock implementation: retry-loop semantics correct, released on exception/early return on both msvcrt and fcntl paths, lock file under gitignored tasks/.runtime only
- R-03: [review] tests genuinely prove serialization (the lock-disabled control shows the collision the lock prevents) and release after failure/refusal
- R-04: [review] no unrelated changes beyond Allowed files; suite clean at 330dd8578fbd1ff90f7ad5358f2bcad84f94265b

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (169 passed / 0 failed) - evidence: .agentsflower/tasks/.runtime/T-429.evidence/T-429.check-test_studio.txt
Criteria:
- R-01: pass - every mint-check-write call site inside `_register_task_pool_locked` runs while `register_task_pool` holds `_registration_lock` (studio.py:1145-1148): `_next_task_number` mint read (1156), `ledger.load` (1164), intra-batch duplicate check, per-task conflict checks via `tasks_dir.glob` + `ledger.header` + `idx_map` (~1390-1437), task/plan `write_text` (1456), rollback `unlink` (1479), `ledger.save` (1485). Refusal early-returns still exit through the lock's finally, and a second caller computes `next_num` inside the lock so it re-reads fresh state. Reading note: I read "every path" as the registration mint-check-write sequence per the Goal scope. The only other `_next_task_number` caller, `synthesize_tasks_from_chat` (996), is a read-only speculative seed for draft ids; at registration those explicit ids pass the locked conflict check, so a stale seed yields distinct IDs or a refusal, never a duplicate. Non-minting writers outside the lock are listed under New defects. evidence: .agentsflower/tasks/.runtime/T-429.evidence/T-429.review-notes.md
- R-02: pass - `_registration_lock` (studio.py:1108-1143) is a faithful mirror of `machine_capacity._locked`: `a+b` open, `b"0"` byte seed, `seek(0)`; Windows `msvcrt.locking` LK_NBLCK retry loop 100x50ms then TimeoutError (bounded wait, same semantics as the mirrored primitive the contract prescribed); POSIX blocking `fcntl.flock` LOCK_EX; `finally` re-seeks to 0 and unlocks (LK_UNLCK / LOCK_UN) on every exit including exception and early refusal. Lock file `flow_root/tasks/.runtime/register.lock` sits under `.agentsflower/tasks/.runtime/` — gitignored via .gitignore:9 (verified with `git check-ignore -v`) and seeded into installed projects by install.py GITIGNORE line 114; no leak into real projects or git.
- R-03: pass - `test_register_pool_serializes_concurrent_mint` runs the SAME fixture twice: with `_registration_lock` patched to `nullcontext` a barrier on the first `write_text` into tasks_dir forces a deterministic interleave and both threads mint the same number, leaving two `T-NNN-*.md` files and at most one ledger row (the collision the lock prevents); with the lock active the second caller serializes, re-mints a distinct number, both register and both ledger rows exist. `test_register_pool_releases_lock_after_failure_and_refusal` registers successfully after an induced mid-write `OSError` and again after an explicit-id conflict refusal with a fresh distinct ID. Both executed green in the check run.
- R-04: pass - `git show --stat` on 330dd857 touches only `.agentsflower/tools/studio.py` and `.agentsflower/tests/test_studio.py` ( evidence: .agentsflower/tasks/.runtime/T-429.evidence/T-429.diff-stat.txt .agentsflower/tasks/.runtime/T-429.evidence/T-429.check-full-suite.txt;
New defects (outside the task):
- `move_task_stage` (studio.py ~1615-1800) writes task files (`ledger._write_atomic` ~1775) and ledger rows (`ledger.save` ~1794) outside `_registration_lock`: a stage move concurrent with `register_task_pool` can lose the registration's appended ledger row via read-modify-write. Pre-existing hazard the T-338 lock does not cover.
- The single-task create handler in `do_POST` (~4640-4720) writes `T-NNN-slug.md` directly and invokes `ledger.py add` via subprocess outside the lock; it can interleave with a locked registration (a file landing between the conflict glob and the write).
- Seconding the developer's note: `ledger._write_atomic` uses a shared `tasks.md.tmp` name that collides under concurrent savers on Windows; mitigated on the registration path only.
Cannot verify, needs:
- The fcntl branch cannot execute on this Windows host; assessed by reading only — it is the same proven shape as `machine_capacity._locked`.
Proposed memory updates:
- known-issues candidate: unserialized task/ledger writers relative to `_registration_lock` — `move_task_stage` read-modify-write and the single-task create handler; plus the `ledger._write_atomic` shared tmp-name issue already proposed by the T-338 developer.
