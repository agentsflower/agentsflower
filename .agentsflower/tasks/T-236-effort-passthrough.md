# T-236: Effort passthrough to launch (F02b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-235
Independent check: tester
Branch: t-236-effort-passthrough
Worktree: E:/Projects/AgentFlow/worktrees/t-236-effort-passthrough
Resume: none

## Goal

The model+effort a generated/API task declares must reach the launch intact. Trace the value from Task File `Model:` through `gate.parse_model` into the worker launch; prove effort is not dropped, defaulted, or rewritten. Fix the earliest loss point only.

## Read first

- `.agentsflower/tools/studio.py` (task generation + launch call)
- `.agentsflower/tools/gate.py` (`parse_model`)
- `.agentsflower/tools/run_task.py` (model/effort use)

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tools/gate.py`
- `.agentsflower/tests/test_studio.py`
- `.agentsflower/tests/test_gate.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] E-01: A task declaring `Model: swe-2-max` (or equivalent non-default effort) launches with
  exactly that model/effort - proven at the launch boundary, not by parsing alone.
- [ ] E-02: Default/unspecified Model keeps current default behavior.
- [ ] E-03: Malformed model strings still refuse per parse_model rules.
- [ ] E-04: Regression coverage executes nonzero passthrough cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: 3e91b5a on t-236-effort-passthrough
Files:
- .agentsflower/tools/studio.py - register_task_pool writes `Model: <model>, effort=<effort>` (was `Model: <model>`); the declared effort died at task generation - the separate `Effort:` line is never parsed - the earliest loss point
- .agentsflower/tests/test_gate.py - new EffortPassthroughTests: pool register -> gate.parse -> run_task.tool_argv, the launch boundary run_task.py:1902 uses
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (851 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- E-01: pass - registered task carries `Model: claude-opus-5.5, effort=max`, parses to (claude-opus-5.5, max) and resolves to argv `--model claude-opus-5.5 --effort max`; devin's `swe-2-max`/`max` reaches `--model swe-2-max` with no --effort flag - evidence: .agentsflower/tests/test_gate.py EffortPassthroughTests
- E-02: pass - a task with no Model line parses to (None, None) and adds no --model/--effort flags; parse_model untouched - evidence: .agentsflower/tests/test_gate.py
- E-03: pass - `Model: <model>` still yields (None, None); `Model: swe-2-max, effort` (no `=`) still yields effort None - evidence: .agentsflower/tests/test_gate.py
- E-04: pass - 4 nonzero passthrough cases execute at the argv boundary (claude register->argv, devin tier, unspecified default, malformed refusals) - evidence: .agentsflower/tests/test_gate.py
Found, not fixed:
- `/api/task/create` (studio.py ~4423-4536) never reads an `effort` body field, so a caller-declared effort is silently dropped before its Task File is written; supporting it is an API addition beyond 'fix the earliest loss point only'
Proposed memory updates:
- none
