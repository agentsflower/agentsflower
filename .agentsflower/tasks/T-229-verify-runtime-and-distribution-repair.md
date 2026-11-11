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
