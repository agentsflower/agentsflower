# T-225: Complete runtime and distribution repair

Role: developer
Tool: devin
Model: swe-2-max, effort=max
Routing exception: User-approved temporary Stage 9 repair exception on Devin max, 2026-11-11.
Stage: 9
Depends on: T-212
Independent check: tester
Branch: t-225-complete-runtime-and-distribution-repair
Worktree: E:/Projects/AgentFlow/worktrees/t-225-complete-runtime-and-distribution-repair
Resume: none

## Goal

Finish the Stage 9 repair using the already committed core draft. FIRST apply
`git cherry-pick --no-commit 7944218324648739e95815dad477e4ad78735f9b`
in this worktree, then complete and correct it. This preserves the previous
implementation without requiring its premature acceptance. Produce one final
repair commit against main, retaining the 2.18.2 release if it is still pending.

The previous full suite had 658 passed and one watchdog failure. Do not spend
another baseline full-suite run rediscovering it. Start with its focused test,
fix the cause without weakening/skipping it, then work through the concrete
remaining modules below and run the whole suite after the coherent repair.

Two known core corrections are mandatory:

- route.py's MIN_SELECTION_PROB=0.02 cutoff only catches the 1% example.
  For a valid answer A=0.98/B=0.02, confidence=0.96, or A=0.96/B=0.04,
  confidence=0.92, policy selecting B still incorrectly borrows A's confidence.
  Make the chosen candidate's probability control its own automatic decision
  consistently in BOTH route.py and plan_route.py. Add parameterized fixtures.
  Preserve the explicit confirmation requirement and user model preferences.
- test_worker_watchdog.WorkerWatchdogTests.test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease
  failed after the watchdog killed the fake worker but reported its sleep(120)
  descendant as a managed leftover. Diagnose the actual process identity and
  cleanup/lease behavior on Windows; do not disable the test or ignore live
  descendants to make it pass.

Use concrete files and criteria, avoiding another full-repository survey.
Original detailed contracts are under E:/Projects/AgentFlow/code/.agentsflower/tasks/
(T-211,T-213,T-216,T-217,T-218,T-221), and T-224 contains the core Result.

## Read first

- `AGENTS.md`
- `.agentsflower/docs/project-rules.md`
- `E:/Projects/AgentFlow/code/.agentsflower/tasks/T-223-complete-agentsflower-repair.md`

## Allowed files

- `.agentsflower/tools/`
- `.agentsflower/tools/run_task.py`
- `.agentsflower/tools/conductor.ps1`
- `.agentsflower/tools/conductor-panel.ps1`
- `.agentsflower/tools/tick.py`
- `.agentsflower/tools/studio.py`
- `.agentsflower/tools/mcp_server.py`
- `.agentsflower/tools/machine_capacity.py`
- `.agentsflower/tools/dispatch.py`
- `.agentsflower/tools/route_report.py`
- `.agentsflower/tools/upstream.py`
- `.agentsflower/tools/hooks.py`
- `.agentsflower/tools/cli.py`
- `.agentsflower/tools/ledger.py`
- `.agentsflower/tests/`
- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/docs/typesafe.md`
- `.agentsflower/docs/release-validation.md`
- `.agentsflower/docs/stage-revalidation.md`
- `.agentsflower/docs/project-rules.md`
- `.agentsflower/roles/`
- `.agentsflower/commands/`
- `.agentsflower/tasks/_template.md`
- `.agentsflower/studio/`
- `.agentsflower/README.md`
- `README.md`
- `GUIDE.md`
- `GUIDE.ru.md`
- `RELEASE_NOTES.md`
- `MANIFEST.in`
- `.github/workflows/ci.yml`
- `.agentsflower/VERSION`
- `.agentsflower/state/decisions.md`
- `AGENTS.md`
- `CLAUDE.md`
- `CHANGELOG.md`

## Do not touch

- `.agentsflower/state/tasks.md`
- `.agentsflower/state/handoff.md`
- `.agentsflower/docs/project-plan.md`
- Existing project Task Files except the explicitly allowed product template.
- Existing installations, global settings, remotes, pushes, publication and deployment.

## Acceptance criteria

- [ ] C-01: Fix actual paths and distribution/resource names inside check_package.py and check_mcp.py, not only YAML. Wheel/sdist build, installation outside source, installed CLI, empty dashboard and real stdio MCP checks pass in disposable environments. Preserve the matrix and report actual local evidence only.
- [ ] C-02: Probe the worker's concrete model/effort and safe profile settings. Reject an error payload at exit zero. Keep secrets out of diagnostics. Distinguish denied access, holds and capacity; test an adequate backup's own probe and refusal when no usable backup exists. Preserve exact-SHA admission checks.
- [ ] C-03: Fix Windows background role/protocol/tick paths and scheduled-action status. Dry-run neither creates .runtime nor writes reportedFinish. Use isolated Windows fixtures without modifying any existing real scheduled task.
- [ ] C-04: Provider 401 is not authenticated, cached models are labelled stale, and catalogue-only providers are not offered as executable worker/chat backends. Repair actual MCP tool names and mutability descriptions. Test these paths.
- [ ] C-05: Canonical and legacy projects participate in registry, shared capacity, dispatch snapshots, metrics and drift checks; enforce per-project limits. Distinguish check error from drift. Deduplicate parent/code Studio entries while keeping Git context.
- [ ] C-06: Repair manual instructions, stale recovery commands and --project examples, while preserving deliberate compatibility aliases and historical data. Pass focused regressions and the full suite, update release metadata/migration notes, produce one clean scoped commit.
- [ ] C-07: Preserve and verify the inherited install migration, Jev validation and exact-SHA core patch. Correct selected-candidate confidence for valid 1%, 2% and 4% cases in routing and planning. The watchdog regression passes with safe process-tree cleanup and released leases. The final full suite has no failures; a pre-existing failure cannot be labelled pass.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `python .agentsflower/tests/check_package.py`
- `python .agentsflower/tests/check_mcp.py`
- `git diff --check`

## Result
