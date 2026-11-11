# T-229: Independently verify the runtime and distribution repair

Role: tester
Tool: devin
Model: swe-2-max, effort=max
Stage: 9
Depends on: none
Verifies: T-225 @ d6b4e759c0e1b25e3310500b1374d09c43455051
Independent check: none - independent reviewer

## Goal

Independently review this exact artifact in a fresh detached checkout and
session. T-225 is the Stage 9 runtime and distribution repair (criteria
C-01..C-07 in its contract): distribution/resource paths and installed CLI/MCP
checks, worker preflight probes and launch-outcome classification, Windows
background role/protocol paths and scheduled-action handling, provider auth
and stale-catalogue behaviour, dual-layout (canonical `.agentsflower/` +
legacy `.agentflow/`) registry/capacity/dispatch/metrics/drift/Studio dedup,
manual/recovery/CLI docs repairs, preserved T-224 core (install migration,
Jev validation, exact-SHA) plus corrected selected-candidate confidence and
watchdog process-tree cleanup with lease release.

Prove the behaviour by reproduction - do not trust the Developer Result or
the tests alone. Do not change code, the Developer worktree, or any record
outside your granted evidence folder. Report the worst criterion as the
verdict.

## Read first

- `E:/Projects/AgentFlow/code/.agentsflower/tasks/T-225-complete-runtime-and-distribution-repair.md`
- `AGENTS.md`
- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/docs/project-rules.md`

## Allowed files

- `.agentsflower/tools/`
- `.agentsflower/tests/`
- `.agentsflower/docs/`
- `.agentsflower/commands/`
- `.agentsflower/roles/`
- `.agentsflower/studio/`
- `.agentsflower/tasks/_template.md`
- `.agentsflower/state/decisions.md`
- `.agentsflower/VERSION`
- `AGENTS.md`
- `CLAUDE.md`
- `CHANGELOG.md`
- `GUIDE.md`
- `GUIDE.ru.md`
- `README.md`
- `RELEASE_NOTES.md`
- `MANIFEST.in`
- `.github/workflows/ci.yml`

## Do not touch

- All source, tests, settings, branches, the Developer worktree and existing
  installations.
- `.agentsflower/state/tasks.md`, `.agentsflower/state/handoff.md`, other
  task files and canonical memory.
- Do not commit. Only write the Result in this task and review evidence in
  the granted folder `.agentsflower/tasks/.runtime/T-229.evidence/`.
- No push, tag, publish, deploy or rollout.

## Acceptance criteria

- [ ] V-01: (C-01) `check_package.py` and `check_mcp.py` pass for real on this
  SHA in disposable environments: wheel+sdist build, install outside the
  source tree, installed `agentsflower`/`agentflow` CLI, canonical layout,
  real stdio MCP handshake with the declared tool surface and mutability
  hints. Reproduce at least one package install and one MCP handshake
  yourself; do not rely on recorded evidence.
- [ ] V-02: (C-02) Worker preflight probes the resolved model/effort with
  concrete argv/env evidence; an exit-0 error payload is rejected; secrets do
  not appear in diagnostics; denied/hold/unavailable/capacity outcomes are
  distinguished; a backup is admitted only on its own passing probe and
  refused when unusable; exact-SHA admission is preserved.
- [ ] V-03: (C-03) Windows conductor paths resolve the actual layout dir;
  scheduled-action registration validates a live script and reports a
  disabled action as disabled; `-DryRun` creates no `tasks/.runtime` and
  writes no `reportedFinish`; fixtures are isolated and no real scheduled
  task is touched.
- [ ] V-04: (C-04) Provider 401/403 probes report unauthenticated; a failed
  refresh serves cached models labelled stale; catalogue-only providers are
  excluded from executable worker/chat backends; MCP tool names and
  mutability annotations are accurate.
- [ ] V-05: (C-05) Registry, shared capacity, dispatch snapshots, metrics
  and drift checks see both canonical and legacy layouts with per-project
  limits; an upstream check error is exit 2 and distinct from drift (exit 1);
  Studio deduplicates parent/code project entries while keeping Git context
  and resolvable aliases.
- [ ] V-06: (C-06+C-07) Printed recovery commands, manual instructions and
  `--project` examples name the live layout; deliberate `agentflow` compat
  aliases and historical references survive; T-224 core (install migration,
  Jev validation, exact-SHA) is preserved; selected-candidate confidence for
  valid 1%/2%/4% picks is corrected in both routing paths; the watchdog
  process-tree cleanup reaps taskkill-orphaned descendants and releases the
  lease with the test unweakened.
- [ ] V-07: Evidence quality: `python -m unittest discover -s
  .agentsflower/tests`, `python .agentsflower/tests/check_package.py`,
  `python .agentsflower/tests/check_mcp.py` and `git diff --check` all pass
  on this exact SHA; `git show --stat d6b4e759c0e1b25e3310500b1374d09c43455051`
  touches only files inside T-225's Allowed list; release metadata
  (`.agentsflower/VERSION`, `AGENTS.md` version line, `CHANGELOG.md` entry,
  dated `decisions.md` entry) are in step.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `python .agentsflower/tests/check_package.py`
- `python .agentsflower/tests/check_mcp.py`
- `git diff --check`

## Result

Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (696 ran / 0 failed / 6 skipped - skips verified opt-ins: 5 mcp_server SDK tests absent in this interpreter + 1 AGENTFLOW_REAL_PLATFORM scenario; evidence: .agentsflower/tasks/.runtime/T-229.evidence/T-229.check_unittest_discover.txt)
- `python .agentsflower/tests/check_package.py` -> pass (wheel+sdist built here; clean venvs installed outside source; agentsflower+agentflow CLIs 2.18.2 run outside the tree; canonical-layout install, --update, ledger and full dashboard on a disposable git project; evidence: .agentsflower/tasks/.runtime/T-229.evidence/T-229.check_package.txt)
- `python .agentsflower/tests/check_mcp.py` -> pass (real stdio handshake against an installed project: exact four-tool default surface, run_gate not read-only, input rejection, orchestrator opt-in, packaged CLI entry; missing-SDK exit 2 names agentsflower-sdlc[mcp]; evidence: .agentsflower/tasks/.runtime/T-229.evidence/T-229.check_mcp.txt)
- `git diff --check` -> pass (clean)
Criteria:
- V-01: pass - reproduced myself, not via recorded evidence: ran .agentsflower/tests/check_package.py and .agentsflower/tests/check_mcp.py verbatim on this SHA (both fully green, disposable venvs under %TEMP%); additionally ran my own real stdio handshake with `mcp` 2.3.0 SDK against .agentsflower/tools/mcp_server.py --enable-graft-tools: graft_query, graft_impact, graft_symbols are actually registered, all read_only_hint=true, agentflow_run_gate mutable, and a graft_symbols call executed successfully; evidence: .agentsflower/tasks/.runtime/T-229.evidence/T-229.check_package.txt, .agentsflower/tasks/.runtime/T-229.evidence/T-229.check_mcp.txt, .agentsflower/tasks/.runtime/T-229.evidence/T-229.graft_handshake.txt
- V-02: pass - resource_check (run_task.py:1239-1346) appends the resolved model/effort to the concrete probe argv (test asserts argv tail per tool incl. effort flag and AGENTFLOW_<TOOL>_ARGS identity); probe_payload_error rejects exit-0 error payloads at BOTH account and model levels as kind=denied without leaking payload contents; env probes recorded only as sha256 probeHash (test_probe_secrets_are_never_serialized runs a real fake-CLI launch: no secret in stdout/stderr or the attempt file, no env handover file); LaunchError.kind distinguishes denied/hold/unavailable/capacity (lease-claim wait); tick.use_backup calls resource_check on the backup's own model/effort and a refused probe keeps the primary (test_backup_probe_runs_and_its_refusal_keeps_the_primary); tester checkout is `git worktree add --detach <sha>` (this review itself runs in exactly that detached d6b4e75 checkout) and gate binds Verifies to the full SHA; focused: test_run_task+test_tick+test_routing_scheduler 141/141; evidence: .agentsflower/tasks/.runtime/T-229.evidence/T-229.v02_focused.txt
- V-03: pass - conductor.ps1 resolves $flowRoot from $PSScriptRoot and prompts name $flowName paths (canonical test asserts no `.agentflow/` in the session log; legacy fixture asserts `.agentflow/` paths); conductor-panel registration throws when the -File script is absent and status prints Disabled for a disabled action; -DryRun creates no tasks/.runtime and leaves conductor.json byte-identical (no reportedFinish); test_conductor 18/18 on THIS host incl. a real Task Scheduler register/disable/unregister roundtrip scoped to the fixture's own task name (filtered by the fixture path) - no real task touched; evidence: .agentsflower/tasks/.runtime/T-229.evidence/T-229.check_unittest_discover.txt
- V-04: pass - _probe_provider marks HTTP 401/403 unauthenticated (authenticated=False, status limited) and serves _stale_catalogue models flagged stale + catalogue_only; project_model_fallback skips providers with reachable=False while a live provider with the same catalogue qualifies (end-to-end API tests on a live studio server); MCP tool names/mutability verified over a real handshake (see V-01); focused: test_studio+test_upstream+test_machine_capacity+test_dispatch+test_route_report 178/178; evidence: .agentsflower/tasks/.runtime/T-229.evidence/T-229.v04v05_focused.txt
- V-05: pass - machine_capacity.project_flow_dir resolves canonical then legacy and backs known_projects, per-project parallel limits in claim/has_capacity and dispatch allocation/grants; dispatch.ready_tasks and route_report resolve each project's own layout scripts ('tick.py is missing'/'route_report.py is not installed', no phantom .agentflow path); upstream.py --check exits 2 on check error vs 1 on drift - reproduced myself: a project whose tick.py is a directory prints 'check error ... drift unknown, not counted as drift' and exits 2, while the same run over the real machine registry checked both .agentsflower and legacy .agentflow projects and exited 1 on genuine drift; _dedupe_projects keys by resolved flow dir, keeps the Git entry and folds the discarded path into aliases which resolve_known_project still serves; evidence: .agentsflower/tasks/.runtime/T-229.evidence/T-229.v04v05_focused.txt, .agentsflower/tasks/.runtime/T-229.evidence/T-229.v05_upstream_check.txt
- V-06: pass - recovery text 'python {FLOW_ROOT.name}/tools/route.py {tid}' (run_task.py:1819), ledger HEAD template and printed commands, docstrings, slash commands, roles and guides name the live layout; zero `.agentflow/` references in commands/roles/_template.md; remaining `.agentflow/` mentions are deliberate (legacy migration docs, stage-revalidation mapping, historical CHANGELOG/decisions entries, the `agentflow` CLI alias itself); AGENTS.md run-task.py->run_task.py fixed (the one surviving `run-task.py` sits inside a dated 2026-10-24 historical decision entry); T-224 core intact: install migration moves .agentflow->.agentsflower preserving state, Jev validate_answers enforces coherence+provenance, exact-SHA per V-02; divergent-pick confidence verified directly: sel_prob 0.01/0.02/0.04 all cap conf to 0.5 band=medium (confirm-only) in route.py AND plan_route.py via shared decision_confidence (parameterized plan_route test covers all three; route covered by the 4% escalation and 10% policy tests); watchdog: pre-kill managed_tree identity snapshot + write_managed, identity-verified sweep, _job_terminate, leftover_processes union incl. recorded orphans; the previously failing test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease passes unweakened standalone (real worker+descendant, real watchdog, leases==[]) and the suite is 14/14; focused: install+scenarios+dashboard+route+plan_route+routing_core 132/132 (1 opt-in skip); evidence: .agentsflower/tasks/.runtime/T-229.evidence/T-229.v06_watchdog.txt, .agentsflower/tasks/.runtime/T-229.evidence/T-229.v06v07_focused.txt, .agentsflower/tasks/.runtime/T-229.evidence/T-229.v06_confidence_scope.txt
- V-07: pass - all four checks green on d6b4e759c0e1b25e3310500b1374d09c43455051 (above); `git show --stat` / diff 5fefa73...d6b4e75 touches 60 files, programmatically verified every one inside T-225's Allowed list; release metadata in step: .agentsflower/VERSION=2.18.2, AGENTS.md 'AgentsFlower version: 2.18.2', CHANGELOG.md '## 2.18.2 - 2026-11-11' covering the full repair scope with migration notes, dated decisions.md entry '## 2026-11-11: T-225 (2.18.2)'; evidence: .agentsflower/tasks/.runtime/T-229.evidence/T-229.git_show_stat.txt, .agentsflower/tasks/.runtime/T-229.evidence/T-229.v06_confidence_scope.txt
New defects (outside the task):
- none found; one observation, not a defect: a divergent pick priced exactly 0.95 computes cap=0.8999... (IEEE boundary) and lands medium instead of high - the error direction only ever tightens toward requiring --confirm
Cannot verify, needs:
- nothing - all criteria checked on this host; the 6 suite skips are documented opt-ins, and the SDK-dependent subset was separately run green inside a disposable mcp 2.3.0 venv (15/15 test_mcp_server)
Proposed memory updates:
- none - the T-225 dated decision entry already records the repair rationale; known-issues already covers the Windows temp-fixture flake class (not hit in this run)
