# T-428: Verify pool ID allocation lock (functional tester)

Role: tester
Tool: devin
Model: swe-2-max
Stage: 10
Depends on: T-338
Independent check: none
Branch: t-428-verify-t338-functional
Worktree: E:/Projects/AgentFlow/worktrees/t-428-verify-t338-functional
Resume: none
Verifies: T-338 @ 330dd8578fbd1ff90f7ad5358f2bcad84f94265b

## Goal

Independently verify T-338 artifact 330dd8578fbd1ff90f7ad5358f2bcad84f94265b: two overlapping register_task_pool calls cannot mint the same ID (the second gets distinct IDs or a refusal, never a duplicate); the cross-process lock is released on every exit path so a crashed/refused call never wedges future registrations. Build your own concurrency fixture (threads or processes) in a checkout of 330dd8578fbd1ff90f7ad5358f2bcad84f94265b - do not just re-run the developer tests.

## Read first

- `.agentsflower/tasks/T-338-pool-id-allocation-lock.md` (contract under test, Result at 330dd8578fbd1ff90f7ad5358f2bcad84f94265b)
- `.agentsflower/tools/studio.py` (_registration_lock, register_task_pool, _register_task_pool_locked)
- `.agentsflower/tools/machine_capacity.py` (_locked - the mirrored lock shape)
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/tasks/.runtime/T-428.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of 330dd8578fbd1ff90f7ad5358f2bcad84f94265b)

## Acceptance criteria

- V-01: [functional] your own two-writer race fixture (threads or two real processes) proves: without the lock the same ID can mint twice (control), with the lock the second call mints a distinct ID or is refused - never a duplicate file or ledger row
- V-02: [functional] after an induced failure inside the locked region AND after a conflict refusal, a subsequent registration succeeds - no wedged lock
- V-03: [functional] single-call behavior unchanged: same files, ledger rows and response shape as a clean registration; idempotent replay unaffected
- V-04: [functional] suite passes at 330dd8578fbd1ff90f7ad5358f2bcad84f94265b; record pass/fail counts

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (169 passed / 0 failed, 122.1s) in detached checkout 330dd8578fbd1ff90f7ad5358f2bcad84f94265b; evidence: .agentsflower/tasks/.runtime/T-428.evidence/T-428.checkout_sha.txt
Criteria:
- V-01: pass - own two-real-process fixture (.agentsflower/tasks/.runtime/T-428.evidence/t428_verify.py; file gate at the first tasks/ write so both callers mint and pass the conflict glob before either writes). Lock bypassed in the children (control): both minted T-001 -> two different Task Files T-001-independent-race-task-a.md / -b.md plus one shared T-001.plan.json, and the ledger kept only 1 T-001 row (second registration lost) - duplicate mint + divergent ledger on disk. Lock active: loser provably blocked (1 write-gate arrival at release vs 2 in control; loser arrived +1.54s later, after the winner's critical section), minted T-001/T-002 - one file and one ledger row each, no duplicates. evidence: .agentsflower/tasks/.runtime/T-428.evidence/T-428.t428_results.json .agentsflower/tasks/.runtime/T-428.evidence/T-428.t428_verify_run1.log .agentsflower/tasks/.runtime/T-428.evidence/T-428.t428_results_run1.json
- V-02: pass - three independent release paths: (a) real child process killed via os._exit(3) while holding _registration_lock -> next registration ok in 0.008s, T-001 (fixtures/crash_release/); (b) OSError injected inside the locked region at ledger.save -> next registration ok, T-002 (fixtures/exc_release/); (c) conflict refusal "conflicting existing task IDs: T-002" -> next registration ok with distinct T-003. No wedged lock anywhere. evidence: .agentsflower/tasks/.runtime/T-428.evidence/T-428.t428_results.json
- V-03: pass - identical fixture registered once under the real lock and once with it bypassed: same response keys [file, files, ok, plan_files, registered, task_id, tasks], byte-equal Task File text (modulo parent path), equal plan JSON (modulo created_at), equal ledger (modulo Updated). Idempotent replay (same id T-050 + same title): ok, registered again, Task File bytes unchanged, file set unchanged, ledger unchanged, still 1 ledger row. evidence: .agentsflower/tasks/.runtime/T-428.evidence/T-428.t428_results.json
- V-04: pass - the listed check ran verbatim at 330dd8578fbd1ff90f7ad5358f2bcad84f94265b: 169 tests, 0 failures (T-428.check_test_studio.log, T-428.checkout_sha.txt).
New defects (outside the task):
- defect candidate (T-337 scope, pre-existing): a failure between the task-file writes and ledger.save leaves an orphan T-NNN Task File + plan with no ledger row - observed in fixtures/exc_release/proj/.agentsflower/tasks/ (T-001 files, no row). The next mint skips the ID, so no reuse and no divergence, but the file permanently occupies an unlisted ID; the write-loop rollback does not cover a ledger.save failure.
Cannot verify, needs:
- none
Proposed memory updates:
- known-issues candidate addendum for the T-338 entry: in the lock-disabled race the ledger diverged via last-writer-wins on rows loaded before the gate (not via the _write_atomic tmp-name collision already recorded); both failure shapes are serialized on the registration path by register.lock.
