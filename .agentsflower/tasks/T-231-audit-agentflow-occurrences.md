# T-231: Audit residual agentflow occurrences and classify migration candidates

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Independent check: none - analytical report artifact only
Branch: t-231-audit-agentflow-occurrences
Worktree: E:/Projects/AgentFlow/worktrees/t-231-audit-agentflow-occurrences
Resume: none

## Goal

Perform a comprehensive code and documentation audit across the 45 specified repository files where "agentflow" or ".agentflow" appears.
Analyze every single occurrence and classify it into one of three distinct categories:
1. `MUST REPLACE`: Active code, import paths, CLI messages, runtime prompt templates, active documentation (`GUIDE.md`, `GUIDE.ru.md`, `runbook/worker-recovery.md`, etc.) where the reference should canonically be `agentsflower` / `.agentsflower`.
2. `PRESERVE_COMPAT`: Deliberate backward-compatibility logic, legacy project migration fixtures (such as test setups in `test_install.py`, `test_layout.py`, `test_workspace.py` verifying that legacy `.agentflow` workspaces can still be imported/upgraded), and compatibility aliases (`agentflow` CLI fallback).
3. `IMMUTABLE_HISTORY`: Historical records (historical decisions in `decisions.md`, past session log entries in `session-log.md`, completed task ledger rows in `tasks.md`, historical notes in roadmap/release notes) that reflect past events and must never be altered for Git audit integrity.

Produce a complete, structured Markdown audit report at `.agentsflower/docs/agentflow-audit-report.md` listing every audited file, line numbers, snippet, classification category, rationale, and proposed replacement action.
Do not modify any production code, tools, or tests in this task — the deliverable is the audit report artifact.

## Files to Audit

1. `.agentsflower/docs/agentflow-production-roadmap.txt`
2. `.agentsflower/docs/skills-ecosystem-catalog.md`
3. `.agentsflower/docs/skills-implementation-roadmap.md`
4. `.agentsflower/docs/stage-revalidation.md`
5. `.agentsflower/docs/stage9-orchestration-handoff.md`
6. `.agentsflower/state/decisions.md`
7. `.agentsflower/state/session-log.md`
8. `.agentsflower/state/tasks.md`
9. `.agentsflower/tests/check_package.py`
10. `.agentsflower/tests/test_approval.py`
11. `.agentsflower/tests/test_cli.py`
12. `.agentsflower/tests/test_conductor.py`
13. `.agentsflower/tests/test_dashboard.py`
14. `.agentsflower/tests/test_dispatch.py`
15. `.agentsflower/tests/test_done_gate.py`
16. `.agentsflower/tests/test_endcheck.py`
17. `.agentsflower/tests/test_hooks.py`
18. `.agentsflower/tests/test_install.py`
19. `.agentsflower/tests/test_launcher_lifecycle.py`
20. `.agentsflower/tests/test_layout.py`
21. `.agentsflower/tests/test_machine_capacity.py`
22. `.agentsflower/tests/test_mcp_server.py`
23. `.agentsflower/tests/test_parallel.py`
24. `.agentsflower/tests/test_power_guard.py`
25. `.agentsflower/tests/test_quota_groups.py`
26. `.agentsflower/tests/test_route_report.py`
27. `.agentsflower/tests/test_route.py`
28. `.agentsflower/tests/test_routing_core.py`
29. `.agentsflower/tests/test_run_task.py`
30. `.agentsflower/tests/test_scenarios.py`
31. `.agentsflower/tests/test_studio.py`
32. `.agentsflower/tests/test_upstream.py`
33. `.agentsflower/tests/test_worker_watchdog.py`
34. `.agentsflower/tests/test_workspace.py`
35. `.agentsflower/tools/accept.py`
36. `.agentsflower/tools/cli.py`
37. `.agentsflower/tools/conductor.ps1`
38. `.agentsflower/tools/gate.py`
39. `.agentsflower/tools/install.py`
40. `.agentsflower/tools/machine_capacity.py`
41. `.agentsflower/tools/studio.py`
42. `.agentsflower/tools/upstream.py`
43. `runbook/worker-recovery.md`
44. `GUIDE.md`
45. `GUIDE.ru.md`
46. `RELEASE_NOTES.md`

## Read first

- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/docs/project-rules.md`
- `AGENTS.md`

## Allowed files

- `.agentsflower/docs/agentflow-audit-report.md`

## Do not touch

- All existing tools, tests, state files, docs, and git configuration.
- Do not commit changes to product source code.

## Acceptance criteria

- [ ] C-01: Complete coverage: every file in the specified list is examined, and all occurrences of "agentflow" or ".agentflow" are inventoried.
- [ ] C-02: Clear taxonomy: each occurrence is classified as `MUST REPLACE`, `PRESERVE_COMPAT`, or `IMMUTABLE_HISTORY`, with concrete reasoning and recommended replacement text.
- [ ] C-03: Durable artifact: `.agentsflower/docs/agentflow-audit-report.md` is generated, syntactically valid, and cleanly structured with summary statistics.
- [ ] C-04: Non-destructive: no existing source or test files are altered. `git diff --check` passes cleanly.

## Checks

- `python -c "import os; assert os.path.exists('.agentsflower/docs/agentflow-audit-report.md')"`
- `git diff --check`

## Result
