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

Outcome: completed
Change: d6b4e759c0e1b25e3310500b1374d09c43455051 on t-225-complete-runtime-and-distribution-repair
Files:
- .agentsflower/tools/route.py - a divergent policy selection (pick != Jev's named choice) caps decision confidence at max(medium, the selected candidate's own probability-derived confidence); replaces the MIN_SELECTION_PROB <2% cutoff so valid 1%/2%/4% picks can never borrow another candidate's confidence, preserving --confirm and preferences
- .agentsflower/tools/plan_route.py - same selected-probability cap applied on the planning recommendation path
- .agentsflower/tools/run_task.py - managed-tree snapshot with start identity persisted before taskkill /T (taskkill orphans deep descendants mid-kill, verified on this host); identity-verified survivor sweep + leftover detection + lease release for watchdog, --stop and timeouts; LaunchError.kind classification; concrete model/effort probe; exit-0 error-payload rejection; denied/hold/unavailable/capacity launch outcomes; independently probed backup admission; layout-aware routing-recovery command
- .agentsflower/tools/tick.py - backup admission requires the backup's own probe; refused-primary -> tested adequate unheld backup switch; capacity waits stay waits
- .agentsflower/tools/conductor.ps1 - layout-aware prompt paths (.agentsflower/.agentflow resolved from the install), -DryRun creates no tasks/.runtime and writes no reportedFinish
- .agentsflower/tools/conductor-panel.ps1 - registration verifies the script exists; status reports a disabled scheduled action as disabled; PowerShell BOM restored for Windows PowerShell 5.1
- .agentsflower/tools/studio.py - provider 401/403 = unauthenticated; failed refresh serves cached models flagged stale with catalogue_only; reachable persisted; project_model_fallback skips non-executable providers; project discovery deduplicates parent/child roots with aliases kept resolvable; version fallback no longer fabricates 2.18.0
- .agentsflower/tools/mcp_server.py - opt-in --enable-graft-tools actually registers read-only graft_query/graft_impact/graft_symbols; mutability annotations correct; missing-SDK diagnostic names agentsflower-sdlc[mcp]
- .agentsflower/tools/machine_capacity.py - project_flow_dir resolves canonical then legacy; capacity rules and known_projects cover both layouts
- .agentsflower/tools/dispatch.py, .agentsflower/tools/route_report.py - tick/report scripts resolved per project layout; no-layout projects report not-installed instead of a phantom .agentflow path
- .agentsflower/tools/upstream.py - drift check resolves both layouts; a check error exits 2 (drift stays 1, clean 0) and is not counted as drift
- .agentsflower/tools/gate.py - inherited flow-dir prompt/criteria work preserved; comment path corrected
- .agentsflower/tools/cli.py - canonical docstring/package names; --project documented in the leading position it actually requires for pass-through subcommands; error text uses the real layout; compat alias kept
- .agentsflower/tools/{accept,hooks,ledger,quota_groups,tick}.py, run-task.ps1 - docstrings, the ledger HEAD template and all printed recovery/next-step commands name the live layout (FLOW_ROOT.name) instead of hardcoded .agentflow
- .agentsflower/tools/local_adapter.py - User-Agent follows VERSION
- .agentsflower/docs/ai-handoff-protocol.md, typesafe.md, release-validation.md, project-rules.md - canonical .agentsflower/ paths, agentsflower-sdlc name, existing-file references; legacy/migration/historical references preserved
- .agentsflower/commands/*.md, roles/{orchestrator,tool-routing}.md, tasks/_template.md - slash commands and role instructions point at existing .agentsflower files; AGENTS.md run-task.py -> run_task.py
- GUIDE.md, GUIDE.ru.md - --project shown before the subcommand; leading-position rule documented
- CHANGELOG.md - 2.18.2 entry extended to the full repair scope with migration notes
- .agentsflower/state/decisions.md - dated 2026-11-11 T-225 entry
- tests: test_scenarios.py fixture on .agentsflower (+roles/protocol files so generated prompts resolve) with LegacyScenarioFixture keeping .agentflow coverage and an A-03 prompt-path-existence check; test_dashboard.py golden synced to canonical DEFINITIONS; check_package.py/check_mcp.py verify the real agentsflower-sdlc layout/CLI/stdio handshake; routing/scheduler/tick/run_task/machine_capacity/studio/dispatch/upstream/route_report/install/conductor tests extended per contract
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (696 ran / 0 failed / 6 skipped - skips are documented opt-ins: real platform CLI, real Task Scheduler, absent MCP SDK)
- `python .agentsflower/tests/check_package.py` -> pass (wheel+sdist build, clean install outside source, installed agentsflower/agentflow CLI 2.18.2, canonical layout install, empty-project dashboard; disposable venvs)
- `python .agentsflower/tests/check_mcp.py` -> pass (missing-SDK diagnostic, stdio handshake, exact default/orchestrator tool surface, mutability hints, packaged CLI, disposable venvs)
- `git diff --check` -> pass (clean)
- focused: watchdog tests 14/14 (test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease passes); routing core+route+plan_route+scheduler; conductor 18/18 incl. real Task Scheduler registration; studio 129/129; scenarios 13/13; install 23/23; upstream 13/13
Criteria:
- C-01: pass - check_package.py/check_mcp.py exercise real paths/resources for agentsflower-sdlc: wheel/sdist, outside-source install, installed CLI (agentsflower + agentflow alias), canonical layout install, empty dashboard, real stdio MCP handshake; evidence above is actual local runs
- C-02: pass - run_task.py probes the concrete model/effort (argv + env-args tables), rejects exit-0 error payloads, masks secrets; LaunchError.kind distinguishes denied/hold/unavailable/capacity; backups probed independently and refused when unusable; exact-SHA admission preserved; 68 run_task + 60 tick + 13 routing_scheduler tests green
- C-03: pass - conductor prompts/status use the actual layout dir; scheduled action validated against a live script; disabled shown as disabled; -Once -DryRun creates no .runtime and writes no reportedFinish, leaving completion for the next real tick; isolated Windows fixtures only (18/18)
- C-04: pass - 401/403 probes report unauthenticated; failed refresh labels cached models stale; catalogue_only providers excluded from executable fallback; MCP tool names/mutability accurate and graft tools registered when opted in (studio 129/129, mcp 15 + 5 SDK-skips)
- C-05: pass - registry/capacity/dispatch/metrics/upstream see both layouts with per-project limits; check error exits 2 vs drift 1; Studio dedups parent/child keeping Git context and resolvable aliases
- C-06: pass - manual instructions, recovery commands and --project examples repaired to canonical names across protocol/commands/roles/guides/tool docstrings and printed text; deliberate .agentflow/agentflow aliases and historical records kept; release metadata updated (VERSION/AGENTS.md markers 2.18.2, CHANGELOG entry + migration notes, dated decision); suite green; one scoped commit
- C-07: pass - T-224 core preserved (install migration, Jev validation, exact-SHA) and corrected (selected-candidate confidence in both routers; watchdog fixed via process-identity tree cleanup + lease release, test unweakened); final suite has zero failures
Found, not fixed:
- nothing remaining: the pre-existing watchdog failure recorded by T-224 is fixed at the root cause (taskkill /T kills mid-tree parents first, orphaning deeper descendants invisible to live parent-chain walks; Job Objects are inert on this host); the managed-tree snapshot + identity-verified sweep now reaps them and the lease is released
Proposed memory updates:
- the dated 2.18.2 T-225 decision entry is committed with this change (.agentsflower/state/decisions.md); no further memory writes (worker role writes no Canonical Memory)
