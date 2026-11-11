# T-206: Verify telemetry and capacity carrier

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 8
Depends on: none
Verifies: T-205 @ cc9e3f0
Independent check: none - tester task

## Goal

Verify exact carrier commit `cc9e3f0` for telemetry and deterministic capacity
probe tests.

## Read first

- `.agentsflower/tools/route_report.py`
- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_route_report.py`
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/tools/route_report.py`
- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_route_report.py`
- `.agentsflower/tests/test_studio.py`
- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/roles/tool-routing.md`
- `GUIDE.md`
- `GUIDE.ru.md`

## Do not touch

- all source files, Task Files, state, branches, and worktrees

## Setup

Verify detached commit `cc9e3f0`. Use exact full Allowed paths in evidence.

## Port

PORT=8929

## Acceptance criteria

- [ ] V-01: Studio and route telemetry tests pass with disabled ambient state.
- [ ] V-02: Full unittest suite passes.
- [ ] V-03: Exact carrier is clean and in scope.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_route_report.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git status --short`

## Result

Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (124 passed / 0 failed, 37.1s)
- `python -m unittest discover -s .agentsflower/tests -p "test_route_report.py"` -> pass (15 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> pass (644 ran, 0 failed, 4 skipped, 449.1s)
- `git status --short` -> pass (empty output, checkout clean before and after the run)
Criteria:
- V-01: pass - evidence: .agentsflower/tasks/.runtime/T-206.evidence/check1-test_studio.log, .agentsflower/tasks/.runtime/T-206.evidence/check2-test_route_report.log; ran with the checkout's git-ignored .agentsflower/state/project-models.json seeded to enabled:false for all five _PLATFORM_PROBES platforms (devin, claude, codex, agy, ollama) - the exact ambient-disabled condition from the 2026-10-25 known-issues entry that previously failed 5 capacity/probe tests; _pin_repo_project_state now pins repo state so all studio tests and route telemetry tests pass under it.
- V-02: pass - evidence: .agentsflower/tasks/.runtime/T-206.evidence/check3-full-suite.log; full suite run under the same seeded disabled ambient state, "Ran 644 tests ... OK (skipped=4)", no temp-fixture flake observed this run.
- V-03: pass - evidence: .agentsflower/tasks/.runtime/T-206.evidence/carrier-scope.log; checkout is detached at cc9e3f0cbb46916b2563235741096678f3c7429d, `git status --short` empty; `git diff --name-only cc9e3f0^ cc9e3f0` lists exactly the Allowed files: .agentsflower/tools/route_report.py, .agentsflower/tools/studio.py, .agentsflower/tests/test_route_report.py, .agentsflower/tests/test_studio.py, .agentsflower/docs/ai-handoff-protocol.md, .agentsflower/roles/tool-routing.md, GUIDE.md, GUIDE.ru.md.
New defects (outside the task):
- none
Cannot verify, needs:
- none
Proposed memory updates:
- none
