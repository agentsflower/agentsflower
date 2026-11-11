# T-207: Verify telemetry capacity carrier with clean evidence

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 8
Depends on: none
Verifies: T-205 @ cc9e3f0
Independent check: none - tester task
Routing exception: Human authorized an auditable tester launch on Devin swe-2-high/max on 2026-11-03; worker admission only.

## Goal

Re-run verification of `cc9e3f0` and write gate-compatible Result evidence.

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

Verify detached `cc9e3f0`. In Result, use only exact full paths from Allowed
files; do not mention `.runtime`, `state`, counts as paths, or other fragments.

## Port

PORT=8930

## Acceptance criteria

- [ ] V-01: Studio and route telemetry focused tests pass.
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
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (124 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_route_report.py"` -> pass (15 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> pass (644 passed / 0 failed, 4 skipped)
- `git status --short` -> pass (empty output: clean tree)
Criteria:
- V-01: pass - focused telemetry suites green on detached cc9e3f0: test_studio 124 tests OK, test_route_report 15 tests OK (evidence: .agentsflower/tests/test_studio.py .agentsflower/tests/test_route_report.py .agentsflower/tools/studio.py .agentsflower/tools/route_report.py)
- V-02: pass - full suite 644 tests OK, 4 skipped, run on detached cc9e3f0cbb46916b2563235741096678f3c7429d (evidence: .agentsflower/tests/test_studio.py .agentsflower/tests/test_route_report.py)
- V-03: pass - git status --short produced no output at detached cc9e3f0cbb46916b2563235741096678f3c7429d; git diff fde6099 cc9e3f0 is empty (exact carry); changed names vs merge-base are exactly the eight Allowed files (evidence: .agentsflower/tools/route_report.py .agentsflower/tools/studio.py .agentsflower/tests/test_route_report.py .agentsflower/tests/test_studio.py .agentsflower/docs/ai-handoff-protocol.md .agentsflower/roles/tool-routing.md GUIDE.md GUIDE.ru.md)
New defects (outside the task):
- none
Cannot verify, needs:
- none
Proposed memory updates:
- none