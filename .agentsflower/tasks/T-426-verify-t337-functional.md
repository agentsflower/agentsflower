# T-426: Verify pool write atomicity (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-337
Independent check: none
Branch: t-426-verify-t337-functional
Worktree: E:/Projects/AgentFlow/worktrees/t-426-verify-t337-functional
Resume: none
Verifies: T-337 @ 5dcb328e4f92fc722524563c05eb1d42b414418e

## Goal

Independently verify T-337 artifact 5dcb328e4f92fc722524563c05eb1d42b414418e: pool registration is write-atomic (a mid-batch failure leaves zero orphan files and no ledger rows) and intra-batch duplicate resolved ids are refused before any write. Drive your own failure-injection and duplicate-payload reproductions against the real register_task_pool / HTTP endpoint in a checkout of 5dcb328e4f92fc722524563c05eb1d42b414418e - do not just re-run the developer tests.

## Read first

- `.agentsflower/tasks/T-337-pool-write-atomicity.md` (contract under test, Result at 5dcb328e4f92fc722524563c05eb1d42b414418e)
- `.agentsflower/tools/studio.py` (register_task_pool)
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/tasks/.runtime/T-426.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of 5dcb328e4f92fc722524563c05eb1d42b414418e)

## Acceptance criteria

- V-01: [functional] inject a write failure on item N of a multi-item batch (your own monkeypatch/fixture): the call raises, every file that call created is gone, and the ledger/tasks.md is byte-identical to before the call
- V-02: [functional] a batch carrying two items that resolve to the same T-NNN is refused before any write; an explicit id colliding with an auto-minted one is refused; zero files created
- V-03: [functional] happy path unchanged: a clean multi-item batch registers files, plan files and ledger rows exactly as before (idempotent replay still works)
- V-04: [functional] suite passes at 5dcb328e4f92fc722524563c05eb1d42b414418e; record pass/fail counts

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (167 passed / 0 failed, "Ran 167 tests in 116.451s OK", at Verifies SHA 5dcb328e4f92fc722524563c05eb1d42b414418e)
Criteria:
- V-01: pass - own Path.write_text monkeypatch in T-426.repro.py (not the developer fixtures): (a) injected failure on item 3's plan write of a 5-item batch - observed write attempts T-701 md+plan, T-702 md+plan, T-703 md, then raise - the OSError propagates, tasks dir holds only the pre-seeded T-700 files, tasks.md is byte-identical to before the call, no T-70x rows; (b) injected failure on the very first write of a 3-item batch - OSError propagates, zero T-6xx files, no ledger rows. Reading note: on a fresh project the call still leaves a header-only tasks.md - ledger.load bootstraps it at call entry (ledger.py line 80, pre-existing, outside the artifact diff); under a strict "no file exists that did not exist" reading that is a deviation, under the intended "zero orphan pool files, no ledger rows" reading it passes. evidence: .agentsflower/tasks/.runtime/T-426.evidence/T-426.repro.py .agentsflower/tasks/.runtime/T-426.evidence/T-426.repro_output.txt
- V-02: pass - own duplicate payloads: explicit duplicate T-650 on items 1 and 3 of a 3-item batch -> refused ok False naming T-650 (conflicts lists it), zero files, zero rows; auto-minted T-001 colliding with a LATER explicit id -> refused naming T-001, zero files (reverse order of the developer fixture); the same duplicate payload over the real POST /api/task/pool/register endpoint on a live StudioHandler -> HTTP 400, ok False, zero files. Every refusal returns before any write. evidence: .agentsflower/tasks/.runtime/T-426.evidence/T-426.repro.py .agentsflower/tasks/.runtime/T-426.evidence/T-426.repro_output.txt
- V-03: pass - clean 3-item batch registers T-801..T-803: 3 task files + 3 plan files (task_id matches) + 3 ledger rows + unchanged response shape (ok/registered/files/plan_files/tasks/task_id/file); identical replay -> ok True, same registered ids, all files and tasks.md byte-identical, no duplicated rows; mixed replay (3 identical + new T-804) registers all four, leaves replayed files untouched, ledger grows to exactly 4 rows. evidence: .agentsflower/tasks/.runtime/T-426.evidence/T-426.repro_output.txt
- V-04: pass - verbatim Checks command run in this disposable checkout at 5dcb328e4f92fc722524563c05eb1d42b414418e (detached HEAD, clean worktree): Ran 167 tests in 116.451s, OK. evidence: .agentsflower/tasks/.runtime/T-426.evidence/T-426.check1_test_studio.txt
New defects (outside the task):
- Residual half-registration window outside the contract's write-loop scope: when ledger.save itself raises after all file writes succeeded (patched to raise, case V-01c in the repro), the batch's task and plan files stay on disk with no ledger rows - the same files-without-rows inconsistency, narrowed to the save window. The contract rolls back only on exceptions during the write loop, so B-01 as written is not violated; candidate hardening for a later task.
- Pre-existing bootstrap: ledger.load creates a header-only tasks.md at register_task_pool entry, so even a refused or failed batch on a fresh project leaves the empty ledger skeleton (zero rows). Not introduced by the artifact.
Cannot verify, needs:
- none
Proposed memory updates:
- known-issues candidate: register_task_pool still leaves orphan task/plan files if ledger.save raises after the write loop (observed at 5dcb328e by T-426); rollback covers only the write loop.
