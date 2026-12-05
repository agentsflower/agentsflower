# T-427: Review pool write atomicity (review tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-337
Independent check: none
Branch: t-427-review-t337
Worktree: E:/Projects/AgentFlow/worktrees/t-427-review-t337
Resume: none
Verifies: T-337 @ 5dcb328e4f92fc722524563c05eb1d42b414418e

## Goal

Independently review T-337 artifact 5dcb328e4f92fc722524563c05eb1d42b414418e: the rollback only removes files THIS call created (no deletion of pre-existing or foreign files); the duplicate check runs before any write and covers explicit+minted collisions; ledger.save still runs strictly after all writes; happy-path shape is backward compatible. Read the diff and code yourself.

## Read first

- `.agentsflower/tasks/T-337-pool-write-atomicity.md` (contract under test, Result at 5dcb328e4f92fc722524563c05eb1d42b414418e)
- `.agentsflower/tools/studio.py` (register_task_pool)
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/tasks/.runtime/T-427.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of 5dcb328e4f92fc722524563c05eb1d42b414418e)

## Acceptance criteria

- R-01: [review] rollback correctness: enumerate the unlink sites in the changed code; each may only name files appended to the this-call-created list (verify the list is populated only inside this call, never from pre-existing paths); pre-existing task files, plan files and foreign files cannot be deleted; check the disclosed stale plan.json exposure matches what the code actually preserves
- R-02: [review] duplicate detection covers all resolution shapes (explicit, minted, mixed) and runs strictly before the first write
- R-03: [review] tests genuinely exercise failure injection and duplicate cases, not only happy paths
- R-04: [review] no unrelated changes beyond Allowed files; suite clean at 5dcb328e4f92fc722524563c05eb1d42b414418e

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (167 passed / 0 failed, evidence: .agentsflower/tasks/.runtime/T-427.evidence/T-427.check-test_studio.txt)
Criteria:
- R-01: pass - the changed code contains exactly one unlink site, the rollback loop at studio.py 1434-1438; it iterates only `written_paths`, a call-local list initialized at 1401 and appended solely at 1412 behind `if not path.exists()`, so it can only name this call's own new file_path/plan_path inside tasks_dir (names derived from normalized tid + sanitized slug, so no foreign path can enter); pre-existing files are overwritten but never unlinked; the disclosed stale T-NNN.plan.json exposure matches the code exactly: a pre-existing plan.json is not in written_paths, keeps the overwritten content after rollback, same exposure as before - evidence: .agentsflower/tasks/.runtime/T-427.evidence/T-427.diff-5dcb328e.txt .agentsflower/tasks/.runtime/T-427.evidence/T-427.unlink-sites.txt
- R-02: pass - dedup at 1351-1367 scans the resolved `tid` of every `prepared` item after id normalization/minting (1130-1133) and `.upper()`, so explicit+explicit, explicit+minted in either order, and any minted collision are refused with ok False and the duplicated ids named; runs before the existing-conflict check (1369) and strictly before the first write_text (1413); the only earlier filesystem touch is tasks_dir.mkdir at 1110 (pre-existing behavior, creates no task files)
- R-03: pass - test_register_pool_write_failure_rolls_back_created_files injects OSError via patch.object(Path, "write_text") on the 3rd item of a 5-task batch and asserts propagation, file-set equality with pre-call state and a byte-identical ledger; test_register_pool_refuses_duplicate_ids_within_batch (explicit+explicit) and test_register_pool_refuses_explicit_id_colliding_with_minted (explicit vs auto-minted) assert ok False naming the id plus zero T-* files created
- R-04: pass - commit 5dcb328e touches only .agentsflower/tools/studio.py and .agentsflower/tests/test_studio.py, both Allowed files; full suite at this commit: 900 passed / 0 failed (6 skipped); `git diff --check` clean; worktree left clean - evidence: .agentsflower/tasks/.runtime/T-427.evidence/T-427.check-full-suite.txt
New defects (outside the task):
- none; observation only: a re-registered identical task that already has a ledger row no longer triggers a no-op ledger.save (ledger_changed now set only when a row is written) - response shape and ledger content unchanged, idempotency test passes unmodified
Cannot verify, needs:
- nothing
Proposed memory updates:
- none
