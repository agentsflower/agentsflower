# T-329: Verify idempotent pool registration (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-233 @ f2969e2703310c3e57fdf9be0df271024f7b726b
Independent check: none - independent verifier

## Goal

Independently verify T-233's artifact at the exact SHA `f2969e2703310c3e57fdf9be0df271024f7b726b`
in a fresh detached checkout and session. T-233 made register_task_pool
idempotent: byte-identical contract replays return the same IDs and leave
Task Files, ledger rows and attempt state untouched, while non-identical
same-ID contracts still refuse atomically (T-232).

Procedure, fixed: (1) read the changed code and its caller surface at
this SHA; (2) drive the changed behavior with real inputs proving the
fixed semantics; (3) check error/edge paths are unchanged; (4) run the
Checks; (5) mutation check - temporarily break the fix and confirm the
new tests fail, restore, confirm green; (6) pre-fix baseline - drive the
same inputs on the parent commit and show the defect reproduced there;
(7) exercise the real caller chain end-to-end, not only unit seams.

## Acceptance criteria

- [ ] V-01: Re-registering an identical contract set returns the same
  IDs; file contents and ledger row (Status/Notes/Updated) are
  byte-identical before/after - reproduced via the real API surface.
- [ ] V-02: Replay preserves attempt state, Status and an appended
  Result on existing tasks.
- [ ] V-03: Non-identical same-ID contracts refuse atomically with no
  partial writes (T-232 behavior preserved).
- [ ] V-04: Mixed identical+new batch registers only the new tasks.
- [ ] V-90: Mutation check - temporarily break the fix and confirm the
  new tests fail; restore and confirm green.
- [ ] V-91: Pre-fix baseline - identical replay on the parent commit
  shows the old destructive/reset behavior; before/after evidence.
- [ ] V-92: `git diff --check` clean.
- [ ] V-93: Caller chain - driven through the real HTTP handler/
  register_task_pool entry, not only internals.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (132 passed / 0 failed)
- `git diff --check` -> pass
Criteria:
- V-01: pass - real HTTP replay of identical contracts returned the same IDs [T-201, T-202] with changed_paths=[] and ledger_byte_identical=true; tasks.md bytes equal before and after (evidence: .agentsflower/tasks/.runtime/T-329.evidence/T-329.verify-run.json)
- V-02: pass - appended "Outcome: completed / Change:" Result block intact, ledger Status "in progress" preserved, the .runtime attempt file byte-identical (evidence: .agentsflower/tasks/.runtime/T-329.evidence/T-329.verify-run.json)
- V-03: pass - batch [changed-goal T-201 + new T-205] refused with HTTP 400 conflicts=[T-201]; changed_paths=[] across the whole flow tree and no T-205 file exists, so refusal stayed atomic with no partial writes (evidence: .agentsflower/tasks/.runtime/T-329.evidence/T-329.verify-run.json)
- V-04: pass - batch [identical T-201 + new T-203] registered [T-201, T-203]; only the T-203 task file and plan file were added, tasks.md gained the T-203 row while T-201's file, plan and row stayed untouched (evidence: .agentsflower/tasks/.runtime/T-329.evidence/T-329.verify-run.json)
- V-90: pass - forcing identical_to=None made both new tests red (400 conflict refusals); git restore returned both to OK and left the tree clean (evidence: .agentsflower/tasks/.runtime/T-329.evidence/T-329.mutation-check.md)
- V-91: pass - same driver on parent 96639b7: identical replay returned 200 but rewrote tasks.md, the T-201 task file (wiping the appended Result) and both plan files; ledger_byte_identical, result_append_intact and status_preserved all false, so the old rewrite/reset defect is reproduced (evidence: .agentsflower/tasks/.runtime/T-329.evidence/T-329.baseline-parent.json)
- V-92: pass - `git diff --check` exit 0 on the checked tree; `git diff --check 96639b7 f2969e2` also clean
- V-93: pass - all scenarios drove a live HTTPServer running studio.StudioHandler via POST /api/task/pool/register into register_task_pool; the two new unit tests are likewise StudioApiCase HTTP-level, not internals-only (evidence: .agentsflower/tasks/.runtime/T-329.evidence/T-329.verify-run.json)
Supplementary:
- Full suite at f2969e2 `python -m unittest discover -s .agentsflower/tests` -> 709 tests OK, skipped=6 (evidence: .agentsflower/tasks/.runtime/T-329.evidence/T-329.full-suite.log)
- Code review of the change surface: two-phase scan-then-write keeps refusals atomic; identical replay skips file and plan writes, keeps the existing ledger row and reports the existing file path; ledger.save is gated by ledger_changed; bare-file and missing-ledger-row edges behave consistently with T-232 semantics
New defects (outside the task):
- Minor cosmetic: on identical replay the response's plan_files list names the would-be plan path even though no plan file is written; if the existing task's plan file were missing, the response would name a nonexistent file. No acceptance impact observed.
Cannot verify, needs:
- nothing
Proposed memory updates:
- .agentsflower/state/known-issues.md - independently confirmed the developer's note: an identical replay with a missing ledger row now appends the row without touching files (partial self-heal of the 2026-10-25 silent ledger row drop scenario)
