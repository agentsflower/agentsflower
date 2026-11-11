# T-196: Verify strict-routing telemetry and documentation

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Routing exception: Human authorized an auditable tester launch on Devin swe-2-high/max on 2026-11-03; this exception authorizes only this worker admission and does not replace the telemetry verification.
Stage: 8
Depends on: none
Verifies: T-195 @ 417c0b9
Independent check: none - tester task

## Goal

Independently verify telemetry separation, exception-only behavior, strict
routing documentation, and the complete test suite in commit `417c0b9`.

## Read first

- `.agentsflower/tools/route_report.py`
- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_route_report.py`
- `.agentsflower/tests/test_studio.py`
- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/roles/tool-routing.md`
- `GUIDE.md`
- `GUIDE.ru.md`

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

Verify detached commit `417c0b9`. In Result evidence use exact full paths from
Allowed files only.

## Port

PORT=8921

## Acceptance criteria

- [ ] V-01: Focused route_report and studio telemetry tests pass.
- [ ] V-02: Full unittest suite passes.
- [ ] V-03: Real request IDs, admissions, exceptions, and bypass indicators are separated correctly.
- [ ] V-04: Protocol and guides prohibit Routing exception as admission evidence.
- [ ] V-05: Exact commit is clean and in scope.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_route_report.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git status --short`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_route_report.py"` -> pass (15 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (124 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> pass (644 passed / 0 failed, 4 skipped)
- `git status --short` -> pass (empty output; HEAD detached at 417c0b904607f1013a6fcf8ec790bc85c91e0856, working tree clean before and after the suite)
Criteria:
- V-01: pass - focused telemetry tests green, evidence: .agentsflower/tests/test_route_report.py .agentsflower/tests/test_studio.py .agentsflower/tasks/.runtime/T-196.evidence/T-196.check1_route_report.txt .agentsflower/tasks/.runtime/T-196.evidence/T-196.check2_studio.txt
- V-02: pass - full suite 644 tests OK (skipped=4) on this detached checkout, evidence: .agentsflower/tasks/.runtime/T-196.evidence/T-196.check3_full_suite.txt
- V-03: pass - route_telemetry counts only assessment records carrying a TypeSafe request id (top-level or under jev) as jevCalls and lists jevRequestIds; blocked/failed assessments count as assessments but never as calls; admissions and humanExceptions are separate counts and an exception-only history sets jevBypassed while still being reported; studio _extract_task_runtime_telemetry and get_analytics_costs expose jev_calls/jev_request_ids/routing_admissions/routing_exceptions/jev_bypassed per task plus N/A-honest summary totals; independently re-run on synthetic histories and on this task's real route history (3 real req_* request ids + 1 human-exception, correctly split), evidence: .agentsflower/tools/route_report.py .agentsflower/tools/studio.py .agentsflower/tasks/.runtime/T-196.evidence/T-196.v03_route_report_diff.txt .agentsflower/tasks/.runtime/T-196.evidence/T-196.v03_studio_diff.txt .agentsflower/tasks/.runtime/T-196.evidence/T-196.v03_functional_probe.txt .agentsflower/tasks/.runtime/T-196.route.json
- V-04: pass - protocol Launching workers item 7 states a `Routing exception:` header line is an explanatory note only that never replaces mandatory Jev evidence and never admits a launch; tool-routing step 0 and both guides' launch-checks say the same; Studio task synthesis (pool register and /api/task/create) no longer writes the line, evidence: .agentsflower/docs/ai-handoff-protocol.md .agentsflower/roles/tool-routing.md GUIDE.md GUIDE.ru.md .agentsflower/tasks/.runtime/T-196.evidence/T-196.v04_docs_diff.txt .agentsflower/tasks/.runtime/T-196.evidence/T-196.v03_test_studio_diff.txt
- V-05: pass - HEAD is exactly 417c0b9 (parent 1d94e7f), `git status --short` empty pre- and post-suite, and `git show --stat` shows the commit touches exactly the 8 Allowed files and nothing else, evidence: .agentsflower/tasks/.runtime/T-196.evidence/T-196.v05_commit_stat.txt .agentsflower/tasks/.runtime/T-196.evidence/T-196.check4_git_status.txt
New defects (outside the task):
- none new; confirmed the residuals T-195 already disclosed: .agentsflower/docs/typesafe.md (~lines 55-57) still calls a `Routing exception:` header "the auditable human override", and .agentsflower/tools/route.py assessment_problems()/admission() still admits a launch on the line, recorded as a human-exception event - this attempt T-196#1 was itself admitted that way after 3 real low-confidence assessments; enforcement is T-194's scope per the checked task's Result
Cannot verify, needs:
- none - all checks ran in this detached checkout (AGENTFLOW_TARGET=local)
Proposed memory updates:
- known-issues.md candidate (2026-11-03, T-196): docs now declare a `Routing exception:` header never admits while .agentsflower/tools/route.py still admits on it (recorded as human-exception) until T-194 lands; .agentsflower/docs/typesafe.md needs the same wording sync - both already disclosed in T-195's Result

