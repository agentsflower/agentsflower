# T-416: Review draft vs real Jev labels (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-245 @ e575e2de9b30a2bed8e1c3903c4d9488fbbcabe3
Independent check: none - independent reviewer

## Goal

Review-only verification of T-245's artifact at the exact
SHA `e575e2de9b30a2bed8e1c3903c4d9488fbbcabe3` in a fresh
detached checkout and session. Do not modify anything.

Read `git show e575e2de9b30a2bed8e1c3903c4d9488fbbcabe3`
(studio.py draft/confirmed assessment plumbing + three
test_studio.py tests) and check each item:

- Coverage: confirm the draft marker reaches every
  generated surface - API dicts, Task File header,
  plan.json, register response, ledger Notes - and no
  other generator path writes an assessment without it.
- Binding: confirm get_tasks_data's confirmed branch
  requires the same assessment_problems-usable record
  bound to the current requirementsHash that launch
  admission uses; stale records fall back to draft.
- Consistency: confirm the Task File Assessment header,
  ledger Notes and plan.json cannot disagree for the same
  generated task.
- Tests: confirm the three new tests cover draft label,
  persisted-assessment requirement, and the
  draft/confirmed/stale display distinction with real
  calls.
- Scope: git show --stat names only the two allowed files.
- Honesty: spot-check the Result claims (the five write
  surfaces, the admission binding, both disclosures)
  against the code.

## Acceptance criteria

- [ ] R-01: Every generated surface carries the draft
  marker; no unmarked path.
- [ ] R-02: Confirmed requires the same bound usable
  record launch admission requires.
- [ ] R-03: Header, Notes and plan.json cannot disagree.
- [ ] R-04: Tests cover draft/refuse/confirmed/stale with
  real calls.
- [ ] R-05: Diff scope is two files; no Result claim
  contradicts the code; disclosures accurate.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (clean, no whitespace errors)
Criteria:
- R-01: pass - draft marker on every generated surface of the synthesis/registration path: synthesize API dicts `assessment: "draft"` (studio.py:1057), Task File header `Assessment: draft (heuristic estimate; ...)` (studio.py:1228), plan.json record (studio.py:1292), register response normalized dicts (studio.py:1340), ledger Notes `assessment=draft` (studio.py:1313). The only other task-file writer, `/api/task/create` (studio.py:4465-4560), is guarded behind `synthesis_approved` (403 by default), uses caller-supplied values with no heuristic estimate and writes no assessment claim; disclosed in the Result. No path presents heuristic values as a confirmed assessment.
- R-02: pass - get_tasks_data calls `route.assessment_problems({"id": tid, "file": str(tf)}, rt_dir=tasks_dir / ".runtime")` (studio.py:477-480) - the same record-level gate launch admission runs (`route.admission` -> `assessment_problems`, run_task.py:2031, RT_DIR = FLOW_ROOT/tasks/.runtime, route.py:918-948). Binding is via gate.requirements_hash of the current Task File text; a stale record yields problems, evidence None, `assessment: "draft"` (verified live by test_task_list_distinguishes_draft_from_confirmed_assessment).
- R-03: pass - Task File header, plan.json and ledger Notes are all stamped "draft" unconditionally inside the same register_task_pool block (studio.py:1228, 1292, 1313); the live view derives status from the single authoritative persisted route.py record, so the surfaces cannot disagree for a generated task.
- R-04: pass - three new tests use real calls (POST /api/task/synthesize, POST /api/task/pool/register, route.assessment_problems, studio.get_tasks_data/get_task_context): draft label + no fabricated route record; refused admission without a record ("no recorded routing assessment") and acceptance with a bound usable record; draft -> confirmed -> stale -> draft display. Ran in this checkout: 3/3 OK; whole TestTaskSynthesisAndPool class 28/28 OK in 54s.
- R-05: pass - `git show --stat e575e2de` names only .agentsflower/tools/studio.py (+20/-1) and .agentsflower/tests/test_studio.py (+121). Result claims verified against code: five write surfaces present as claimed; admission binding confirmed at run_task.py:2031; both disclosures accurate - `/api/task/create` writes a bare `Model:` line without a marker (studio.py:4512, guarded path), and studio.js contains no `assessment` occurrence (grep: 0 hits). Claimed full-suite result (873 passed) not re-run here; the directly affected 28-test class passes.
New defects (outside the task):
- none beyond the two already disclosed in the T-245 Result.
Cannot verify, needs:
- nothing.
Proposed memory updates:
- none.
