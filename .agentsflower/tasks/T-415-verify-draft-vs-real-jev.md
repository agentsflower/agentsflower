# T-415: Verify draft vs real Jev labels (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-245 @ e575e2de9b30a2bed8e1c3903c4d9488fbbcabe3
Independent check: none - independent verifier

## Goal

Independently verify T-245's artifact at the exact SHA
`e575e2de9b30a2bed8e1c3903c4d9488fbbcabe3` in a fresh
detached checkout and session. T-245 stamps synthesized
tasks `assessment: "draft"` (task dicts, Task File header,
plan.json, ledger Notes) and makes the tasks API report
`assessment: "confirmed"` only when a persisted route
assessment bound to the current requirementsHash exists.

Procedure, fixed: (1) read `git show
e575e2de9b30a2bed8e1c3903c4d9488fbbcabe3` - studio.py and
test_studio.py only; (2) run test_studio.py green; (3)
independently drive the synthesize endpoint - confirm the
response dicts, the generated Task File header, plan.json
and ledger Notes all carry the draft marker; (4) confirm a
generated task with no persisted assessment fails launch
admission (assessment_problems -> "no recorded routing
assessment"); (5) route the task, then confirm the tasks
API shows assessment confirmed with the record's
band/assessed_at; (6) confirm a stale record (contract
edited after routing) falls back to draft.

## Acceptance criteria

- [ ] V-01: Draft marker present on every generated
  artifact surface (dicts, header, plan.json, Notes).
- [ ] V-02: Launch admission refuses tasks lacking a
  persisted assessment; a bound usable record passes.
- [ ] V-03: Tasks API shows confirmed only for a usable
  bound record, with its band/time passthrough.
- [ ] V-04: Stale-assessment fallback to draft works; all
  checks are nonzero executions.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (153 passed / 0 failed; evidence: .agentsflower/tasks/.runtime/T-415.evidence/T-415.check_unittest_test_studio.log)
- `git diff --check` -> pass (exit 0, empty output; evidence: .agentsflower/tasks/.runtime/T-415.evidence/T-415.check_git_diff_check.log)
Criteria:
- V-01: pass - independently drove POST /api/task/synthesize (all response dicts assessment='draft') and /api/task/pool/register on a disposable attached project: register response dict 'draft', Task File header line 'Assessment: draft (heuristic estimate; a persisted route.py assessment is required before launch)', T-901.plan.json assessment='draft', ledger Notes 'model=swe-2-high; effort=medium; assessment=draft'; no .runtime/T-901.route.json minted; evidence: .agentsflower/tasks/.runtime/T-415.evidence/T-415.drive_t245.log (20 of 20 assertions) .agentsflower/tasks/.runtime/T-415.evidence/T-415.drive_t245.py
- V-02: pass - route.assessment_problems on the generated task returns evidence=None with "no recorded routing assessment: run route.py on the task"; with a persisted schemaVersion-1 record bound to gate.requirements_hash(contract) it returns problems=[] and usable jev evidence
- V-03: pass - studio.get_tasks_data reports assessment='confirmed' only after the bound usable record exists, passing the record's own values through: assessment_band='medium', assessed_at='2026-11-15T04:05:06Z' (independent record, not the test's); get_task_context inherits 'confirmed'; before routing the entry was 'draft' with no band key
- V-04: pass - editing the Task File contract after routing makes the record stale ("the recorded assessment is stale: the task contract changed (requirementsHash differs); route the task again") and the API falls back to 'draft' without band keys; all verifications were nonzero executions (20 independent assertions + 153-test suite)
New defects (outside the task):
- none found; the developer's two out-of-scope notes stand (bare Model: line in the legacy guarded /api/task/create path; studio.js does not render the new assessment field while the API carries it)
Cannot verify, needs:
- none
Proposed memory updates:
- Verified at e575e2d: synthesized tasks self-identify assessment=draft on every artifact surface; 'confirmed' in the tasks API requires a persisted route.py assessment bound to the current requirementsHash, and contract edits revert display to draft.
Notes:
- Verified in disposable detached checkout at e575e2de9b30a2bed8e1c3903c4d9488fbbcabe3; worktree left clean (git status empty, evidence: .agentsflower/tasks/.runtime/T-415.evidence/T-415.worktree_status_after.txt); PYTHONDONTWRITEBYTECODE=1 used so no __pycache__ artifacts were written into the checked tree.
