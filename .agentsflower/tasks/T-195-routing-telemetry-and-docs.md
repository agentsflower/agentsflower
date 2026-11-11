# T-195: Separate Jev request telemetry and strict-routing documentation

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Backup Tool: devin
Backup Model: gemini-4-argon-high, effort=high
Stage: 8
Depends on: none
Independent check: tester
Branch: t-195-routing-telemetry-and-docs
Worktree: E:/Projects/AgentFlow/worktrees/t-195-routing-telemetry-and-docs
Resume: none

## Goal

Report actual Jev assessment responses and request IDs separately from admissions and routing exceptions, with offline fixtures covering real-request and exception-only cases. Align protocol, guides, and migration documentation with strict no-bypass behavior.

## Read first

- `.agentsflower/tasks/T-189-mandatory-jev-no-bypass.md`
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

- `.agentsflower/state/`
- `.agentsflower/tasks/`
- `.agentsflower/tools/route.py`
- `.agentsflower/tools/run_task.py`
- `.agentsflower/tools/tick.py`
- `.agentsflower/tools/dispatch.py`
- release metadata and external repositories

## Setup

nothing

## Port

PORT=8920

## Acceptance criteria

- [ ] C-01: Actual assessment responses/request IDs are counted separately from admissions and exceptions.
- [ ] C-02: T-056-style fixture counts real request IDs; exception-only fixture reports zero Jev calls and an explicit bypass/refused indicator.
- [ ] C-03: No credentials, numeric quotas, or fabricated provider counters are exposed.
- [ ] C-04: Protocol and guides clearly state that Routing exception cannot replace mandatory Jev evidence.
- [ ] C-05: Focused telemetry tests and full suite pass.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_route_report.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result

Outcome: completed
Change: 417c0b9 on t-195-routing-telemetry-and-docs
Files:
- .agentsflower/tools/route_report.py - new route_telemetry() splits a T-NNN.route.json history into real Jev evidence (assessment records carrying the TypeSafe request id) vs admissions/human exceptions; summarize() surfaces assessments/jevCalls/jevRequestIds/jevBypassed and no longer drops exception-only histories; aggregate() adds the same totals and names the provenance; CLI prints a Jev-calls line
- .agentsflower/tools/studio.py - _extract_task_runtime_telemetry reuses route_telemetry and exposes jev_calls/jev_request_ids/routing_admissions/routing_exceptions/jev_bypassed; get_analytics_costs carries them per task and as N/A-honest summary totals; task synthesis (register_task_pool and /api/task/create) no longer writes a fabricated `Routing exception:` header line
- .agentsflower/tests/test_route_report.py - offline T-056-style fixture (two real request ids) and T-057-style exception-only fixture plus failed/blocked and totals cases
- .agentsflower/tests/test_studio.py - runtime telemetry extraction, analytics per-task and summary jev fields, and no `Routing exception` in Studio-generated Task Files
- .agentsflower/docs/ai-handoff-protocol.md - Launching workers item 7: a `Routing exception:` line is an explanatory note only, never evidence, never admits; recorded human-exception events stay audit data counted separately from real request ids
- .agentsflower/roles/tool-routing.md - a launch always needs the persisted ok assessment; the header line admits nothing
- GUIDE.md - launch-checks section aligned to strict no-bypass
- GUIDE.ru.md - same change in Russian
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_route_report.py"` -> pass (15 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (124 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> pass (644 passed / 0 failed, 4 skipped)
- `git diff --check` -> pass
Criteria:
- C-01: pass - route_report.route_telemetry counts only assessment records carrying a request id (evidence: .agentsflower/tools/route_report.py); per-task fields assessments/jevCalls/jevRequestIds/admissions/humanExceptions/jevBypassed in summarize, totals in aggregate (evidence: .agentsflower/tests/test_route_report.py test_real_assessment_request_ids_counted_separately_from_admissions, test_report_totals_separate_jev_calls_from_admissions_and_exceptions); studio analytics exposes the same split per task and in summary (evidence: .agentsflower/tools/studio.py, .agentsflower/tests/test_studio.py test_analytics_surfaces_jev_calls_separately_per_task_and_summary)
- C-02: pass - T-056-style fixture yields jevCalls=2 with both real request ids and jevBypassed=False (evidence: .agentsflower/tests/test_route_report.py test_real_assessment_request_ids_counted_separately_from_admissions); T-057-style exception-only fixture yields jevCalls=0, jevRequestIds=[], humanExceptions=1, jevBypassed=True and is still reported (evidence: same file test_exception_only_history_reports_zero_jev_calls_and_bypass; .agentsflower/tests/test_studio.py test_jev_requests_counted_separately_from_admissions_and_exceptions)
- C-03: pass - only recorded request ids and event counts are reported; no credentials, no quota figures, no provider-dashboard counters are read or fabricated - the aggregate note states a provider dashboard counter is not evidence (evidence: .agentsflower/tools/route_report.py aggregate note; fixtures are fully offline)
- C-04: pass - protocol states the line is an explanatory note that never replaces mandatory Jev evidence and never admits (evidence: .agentsflower/docs/ai-handoff-protocol.md Launching workers item 7); tool-routing.md step 0 and GUIDE.md/GUIDE.ru.md launch-checks say the same; Studio no longer generates the line at all (evidence: .agentsflower/tests/test_studio.py test_synthesized_task_files_carry_no_agent_routing_exception)
- C-05: pass - focused telemetry tests and the full suite pass (Checks above)
Found, not fixed:
- .agentsflower/docs/typesafe.md (lines 55-57) still calls a `Routing exception:` header "the auditable human override"; outside this task's Allowed files - needs a scoped doc sync with T-194's enforcement.
- .agentsflower/tasks/_template.md documents the optional `Routing exception:` header field; `.agentsflower/tasks/` is do-not-touch.
- .agentsflower/tools/route.py still admits on the header line and suggests writing one in its refusal message; enforcement is T-194's scope - this branch's docs describe the strict target behavior.
- Pre-existing studio defect found by the new fixture: /api/task/create falls back to the host repo's tools/ledger.py when the target project lacks its own, writing the ledger row into the host project's tasks.md instead of the target's (the fixture now supplies a project-local stub, matching an installed project). Bounded fix: drop the fallback or reuse register_task_pool's in-process ledger.save.
Proposed memory updates:
- decisions.md candidate (2026-11-03, T-195): strict no-bypass - a `Routing exception:` header is an explanatory note only; Studio no longer fabricates it; Jev telemetry counts recorded TypeSafe request ids separately from admissions and human exceptions, and provider dashboard counters are not evidence.
- known-issues.md candidate: /api/task/create ledger fallback can write rows into the Studio host project's tasks.md when the target project has no tools/ledger.py; stub or in-process ledger.save in fixtures until fixed.
