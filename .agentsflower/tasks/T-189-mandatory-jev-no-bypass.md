# T-189: Enforce mandatory Jev assessment without routing-exception bypass

Role: developer
Tool: devin
Model: swe-2-max
Stage: 8
Depends on: none
Branch: t-189-mandatory-jev-no-bypass
Worktree: E:/Projects/AgentFlow/worktrees/t-189-mandatory-jev-no-bypass
Independent check: tester
Resume: none

## Goal

Human explicitly requested on 2026-11-02 that this fix be delivered to the MAIN AgentsFlower project E:/Projects/AgentFlow/code. Make the mandatory Jev task assessment non-bypassable by an agent-authored Task File line. Reproduction: Gemini to Word site T-057 was launched with no assessment event at all; its T-057.route.json contains only human-exception overriding 'no recorded routing assessment'. T-056 has real API request IDs req_01a19c82cad47abd8ce0d6e301d73499 and req_01a19c831bba7f7b93bcb5e4eb869043, while user sees zero requests in statistics. Trace that distinction; do not assume dashboard/account counters are the same without evidence. External product repos and task records are read-only evidence, no rollout authorized here.

Current hole is .agentsflower/tools/route.py assessment_problems: if problems and exception, return [] with source human-exception; admission also permits exception to bypass insufficient identity. A paid model authorization was incorrectly treated as authorization to skip Jev entirely. A higher-priced model must NOT imply permission to skip assessment or mask low confidence. Every task/attempt must have a real persisted assessment response, current requirementsHash, request provenance, acceptable confidence/status and adequate resolved model. Medium confidence uses explicit existing orchestrator-confirmation rules; low confidence/error/missing/stale must block. Preserve historical records, no invented request IDs or events. No new default configuration switch allowing the agent to opt out. Routing exception may remain an explanatory note, but cannot replace evidence or authorize weaker identity. Already completed attempts remain historical; new retries need strict admission.

Cover direct run_task.py, manual preparation, automatic tick/dispatch, retries, backups/fallback and resolved env model overrides. Check other entrypoints for bypasses. Enforce before spawn/lease or new in-progress mutation. Low-confidence path should give bounded recovery guidance (clarify task, reassess, verify access); never silently loop paid requests or weaken gates. Clarify that confidence in Jev classification is distinct from model price/capability.

Statistics: report actual assessment API responses/request IDs separately from admissions and exceptions. Identify existing telemetry path (route_report, Studio analytics) and produce tested narrow correction if needed; do not fabricate external provider counter data. Include nonzero request count from real T-056-style fixture and zero Jev calls for T-057 exception-only fixture, with explicit bypass/refused indicator. No numeric quotas/secrets exposed. Regression fixtures must be offline, not paid live inference. Independent exact-SHA tester required before acceptance.

Release metadata VERSION/CHANGELOG and overlapping analytics/docs are owned by open T-188. This task is registered BLOCKED awaiting main-project orchestrator scheduling and serialized file ownership. Do NOT stop T-188 or overwrite its drafts. Coordinator may split a core implementation and serialized docs/release follow-up, with equivalent acceptance. Update protocol/guides and migration note to remove advice that an agent-written Routing exception can bypass mandatory Jev. Full suite required under root AGENTS.md. Do not publish/tag/push or roll out to installed projects as part of this task.

## Read first

- AGENTS.md
- .agentsflower/docs/project-rules.md
- .agentsflower/tools/route.py
- .agentsflower/tools/run_task.py
- .agentsflower/tools/tick.py
- .agentsflower/tasks/T-188-finalize-preserved-graph-analytics.md

## Allowed files

- .agentsflower/tools/route.py
- .agentsflower/tools/run_task.py
- .agentsflower/tools/tick.py
- .agentsflower/tools/dispatch.py
- .agentsflower/tools/route_report.py
- .agentsflower/tools/studio.py
- .agentsflower/tests/test_route.py
- .agentsflower/tests/test_routing_core.py
- .agentsflower/tests/test_routing_scheduler.py
- .agentsflower/tests/test_route_report.py
- .agentsflower/tests/test_run_task.py
- .agentsflower/tests/test_studio.py
- .agentsflower/docs/ai-handoff-protocol.md
- .agentsflower/roles/tool-routing.md
- .agentsflower/VERSION
- CHANGELOG.md
- RELEASE_NOTES.md
- GUIDE.md
- GUIDE.ru.md

## Do not touch

- Other live tasks/worktrees, including T-188 drafts
- External projects or their runtime evidence
- Remote configuration, production, push, tags, secrets
- Canonical Memory except own MAIN Result

## Setup

nothing

## Port

PORT=8919

## Acceptance criteria

- [ ] C-01: Missing/malformed/failed/low-confidence/stale assessment is refused even with Routing exception, before spawn/lease/in-progress; real current acceptable Jev evidence admits adequate models.
- [ ] C-02: Task header, environment overrides, manual mode, automatic dispatch/tick, retry/fallback/backup cannot bypass evidence or downgrade assessed adequacy.
- [ ] C-03: Request telemetry counts actual assessment responses separately from admissions/exceptions; exception-only fixture never claims a Jev request; T-056-style actual IDs counted correctly.
- [ ] C-04: Low-confidence recovery has bounded actionable guidance; price/model upgrade does not manufacture confidence; no credentials exposed and historical events preserved.
- [ ] C-05: Protocol/guides/release migration match strict behavior; version/release file ownership serialized with T-188; no external rollout.
- [ ] C-06: Focused negative/positive regression tests and root full suite pass, independent tester verifies the exact developer SHA before acceptance.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_route.py`
- `python -m unittest discover -s .agentsflower/tests -p test_route_report.py`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result

