# T-323: Verify jev JSON type safety (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-254 @ 8c116488a7135d21ae331bc9f74c8bee98c67b1a
Independent check: none - independent verifier

## Goal

Independently verify T-254's artifact at the exact SHA `8c116488a7135d21ae331bc9f74c8bee98c67b1a` in a fresh
detached checkout and session. T-254 made route.py ask() validate the Jev HTTP 200 body is a dict carrying an answers object before indexing; any other shape persists a failed diagnostic assessment instead of TypeError.

Procedure, fixed: (1) read the changed code and its caller surface at
this SHA; (2) drive the changed behavior with real inputs proving the
fixed semantics; (3) check error/edge paths are unchanged; (4) run the
Checks; (5) mutation check - temporarily break the fix and confirm the
new tests fail, restore, confirm green; (6) pre-fix baseline - drive the
same inputs on the parent commit and show the defect reproduced there;
(7) exercise the real caller chain end-to-end, not only unit seams.

## Acceptance criteria

- [ ] V-01: HTTP 200 with top-level list/null/string/number body ->
  persisted failed assessment (or NoDecision) with diagnosable reason;
  no uncaught TypeError or KeyError.
- [ ] V-02: HTTP 200 object missing answers -> same safe failure path.
- [ ] V-03: A well-formed response still routes and persists as before.
- [ ] V-04: Coverage executes nonzero cases via the injected opener for
  each malformed shape and the healthy one.
- [ ] V-90: Mutation check - temporarily break the fix and confirm the
  new tests fail; restore and confirm green.
- [ ] V-91: Pre-fix baseline - the same inputs on the parent commit
  reproduce the original defect; show before/after evidence.
- [ ] V-92: `git diff --check` clean; the known environmental
  test_git_init_dry_run_creates_nothing failure is not a defect of this
  artifact (documented: temp fixtures sit inside the user-profile git
  work tree on this host, fails identically on the unmodified base).
- [ ] V-93: Caller chain - drive the change through its real entry
  point/caller end-to-end and confirm the fixed semantics reach the
  caller's observable output.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_route.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_route.py"` -> pass (16 passed / 0 failed)
- `git diff --check` -> pass (clean, exit 0; commit range HEAD~1..HEAD also clean)
Criteria:
- V-01: pass - driven through the real CLI against a real local HTTPServer (independent driver T-323.drive.py): bodies "[]", "null", '"text"', "7" each give exit 3 and a persisted record with status "failed" and a diagnosable "HTTP 200 ... not an object" reason; no traceback anywhere; evidence: .agentsflower/tasks/.runtime/T-323.evidence/T-323.drive-fixed.txt .agentsflower/tasks/.runtime/T-323.evidence/T-323.drive.py
- V-02: pass - object missing answers ('{"model": "jev-1.13.0"}') and non-dict answers ('{"answers": []}') take the same safe path: exit 3, persisted failed record "TypeSafe answered HTTP 200 without an 'answers' object"; evidence: .agentsflower/tasks/.runtime/T-323.evidence/T-323.drive-fixed.txt
- V-03: pass - well-formed body routes and persists exactly as before: exit 0, stdout shows full selection (choice, probabilities, backup, request id), persisted status "ok" with choice/backup/jev meta; the 14 pre-existing tests stay green; evidence: .agentsflower/tasks/.runtime/T-323.evidence/T-323.drive-fixed.txt
- V-04: pass - the shipped opener test drives ask() with opener= over 6 malformed shapes ("[]", "null", '"text"', "7", "{}", '{"answers": []}') plus a healthy body asserting answers+requestId; the server-side test covers 5 more shapes; both are executed (nonzero) in the green suite and both go red under V-90
- V-90: pass - removed the 5 added lines in the disposable checkout; the two new tests fail deterministically (FAILED: failures=7 errors=4: rc=1 TypeError tracebacks for non-dict bodies, KeyError persisted reason lacking "HTTP 200" for the missing-answers case); restored via git checkout, file byte-identical, suite green again; evidence: .agentsflower/tasks/.runtime/T-323.evidence/T-323.mutation.txt .agentsflower/tasks/.runtime/T-323.evidence/T-323.restore-green.txt
- V-91: pass - same driver on .agentsflower extracted at parent 787f042: "[]"/"null"/'"text"'/"7" give exit 1 with an uncaught TypeError traceback and NO persisted record; '{"model":...}' persists failed but with undiagnosable "TypeSafe call failed: KeyError" - original defect reproduced, before/after in the two drive logs; evidence: .agentsflower/tasks/.runtime/T-323.evidence/T-323.drive-parent.txt
- V-92: pass - git diff --check clean; full suite at the verified SHA runs 702 tests with exactly one failure, test_git_init_dry_run_creates_nothing, which fails identically on the unmodified parent 787f042 extraction - the documented environmental defect (temp fixtures inside the user-profile git worktree), not a defect of this artifact; evidence: .agentsflower/tasks/.runtime/T-323.evidence/T-323.fullsuite.txt .agentsflower/tasks/.runtime/T-323.evidence/T-323.envfail-parent.txt
- V-93: pass - change exercised through its real entry point end-to-end (route.py main -> gate.parse -> route() -> ask() over a real HTTP POST -> NoDecision -> _log -> persisted .route.json record -> exit code), not only unit seams: the caller's observable stdout line and the persisted record both carry the fixed semantics; evidence: .agentsflower/tasks/.runtime/T-323.evidence/T-323.drive-fixed.txt
New defects (outside the task):
- none; one clarification only - on the parent, a missing-answers body already persisted a failed record (KeyError caught as "TypeSafe call failed: KeyError"), so the fix upgrades that case from undiagnosable to diagnosable rather than from crash to failure; the crash was real only for the non-dict top-level shapes
Cannot verify, needs:
- none
Proposed memory updates:
- none - the test_git_init_dry_run_creates_nothing environmental failure is already documented in T-254's Result and this task's V-92
