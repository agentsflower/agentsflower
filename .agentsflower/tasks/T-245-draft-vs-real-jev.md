# T-245: Draft vs real Jev assessment (F06c)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-244
Independent check: tester
Branch: t-245-draft-vs-real-jev
Worktree: E:/Projects/AgentFlow/worktrees/t-245-draft-vs-real-jev
Resume: none

## Goal

`synthesize_tasks_from_chat`'s heuristic complexity estimate must never be presented as a confirmed Jev assessment: generated tasks must carry an honest draft/unassessed marker and a real persisted Jev assessment is required before the task can execute.

## Read first

- `.agentsflower/tools/studio.py` (assessment fields on generated tasks)
- `.agentsflower/tools/route.py` (assessment persistence) reference
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] D-01: Generated tasks label heuristic estimates as draft/unassessed - consumers cannot
  mistake them for confirmed Jev assessments.
- [ ] D-02: Launch path still requires a real persisted assessment for the generated task.
- [ ] D-03: Confirmed assessments (when one exists) display unchanged.
- [ ] D-04: Regression coverage executes nonzero draft/real distinction cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: e575e2d on t-245-draft-vs-real-jev
Files:
- .agentsflower/tools/studio.py - synthesize stamps each generated task `assessment: "draft"`; register_task_pool writes an `Assessment: draft (heuristic estimate; ...)` header line into generated Task Files, `assessment=draft` into ledger Notes, and `assessment: "draft"` into plan.json and the normalized task dicts; get_tasks_data (inherited by get_task_context) reports `assessment: "confirmed"` plus the record's band/time when route.assessment_problems yields usable evidence bound to the current contract, else `"draft"`
- .agentsflower/tests/test_studio.py - 3 regression tests covering draft labeling, persisted-assessment requirement, and draft/confirmed/stale display distinction
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (873 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- D-01: pass - every generated artifact carries an explicit draft marker: API task dicts, Task File `Assessment: draft` header, plan.json, register response, ledger Notes (.agentsflower/tools/studio.py, .agentsflower/tests/test_studio.py)
- D-02: pass - a generated task without a persisted record fails route.assessment_problems with "no recorded routing assessment"; a usable record bound to the contract's requirementsHash passes (test_generated_task_still_requires_persisted_assessment in .agentsflower/tests/test_studio.py)
- D-03: pass - with a usable persisted assessment the tasks API shows `assessment: "confirmed"` and passes the record's own band/assessed_at through unchanged (test_task_list_distinguishes_draft_from_confirmed_assessment in .agentsflower/tests/test_studio.py)
- D-04: pass - draft label, refused admission, confirmed display and stale-back-to-draft cases all execute with nonzero assertions (.agentsflower/tests/test_studio.py)
Found, not fixed:
- `/api/task/create` still writes a bare `Model:` line without a draft marker (legacy guarded path outside F06c scope).
- studio.js pool/task cards do not render the new `assessment` field (UI file outside Allowed files); the API data carries it.
Proposed memory updates:
- Synthesized tasks now self-identify as `assessment=draft`; "confirmed" requires a persisted route.py assessment bound to the current requirementsHash (same check launch admission runs).
