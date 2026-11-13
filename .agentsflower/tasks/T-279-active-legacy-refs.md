# T-279: Active legacy references (F22c)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-279-active-legacy-refs
Worktree: E:/Projects/AgentFlow/worktrees/t-279-active-legacy-refs
Resume: 651e6f4c540e7923e8cff88a16c913b325c07015

## Goal

Dead `.agentflow`-era references survive in ACTIVE instruction files -
a worker following today's roles/commands/protocol docs can be sent to
paths that no longer exist (the layout is `.agentsflower/`). Fix only
references that are LIVE instructions: things a session actually reads
and acts on (roles, commands, the protocol, project rules, tool-routing,
README/entry instructions inside `.agentsflower/`). Keep: historical
records, planning docs explicitly marked as such, migration/compat
notes that intentionally document the old layout, and strings inside
code that are genuine legacy-layout identifiers.

Method, pinned: run `rg -n '\.agentflow' .agentsflower/roles
.agentsflower/commands .agentsflower/docs`. Decision rules are fixed, no
judgment calls: (1) every hit in `roles/` and `commands/` is
live-instruction -> fix to `.agentsflower/`; (2) in `docs/`, hits inside
these files are historical and must NOT be edited:
`stage9-orchestration-handoff.md`, `stage10-functional-repair-brief.md`,
`stage-revalidation.md` (it documents the layout change on purpose -
keep its examples verbatim), `improvement-plan.md`, `project-plan.md`,
`skills-ecosystem-catalog.md`, `skills-implementation-roadmap.md`,
`release-validation.md` ONLY where the line documents the old layout or
a past migration; (3) all other `docs/` hits are live-instruction -> fix.
List every changed line and every kept line (with its rule) in the
Result. The preserved T-231 contract at
`.agentsflower/tasks/T-231-audit-agentflow-occurrences.md` and its kept
worktree are reference taxonomy - do not delete them.

## Read first

- `.agentsflower/roles/`, `.agentsflower/commands/` (all files)
- `.agentsflower/docs/ai-handoff-protocol.md`, `project-rules.md`,
  `typesafe.md`, `graft.md`, `release-validation.md`,
  `stage-revalidation.md` (the live-instruction docs)
- `.agentsflower/README.md` if present
- `.agentsflower/tasks/T-231-audit-agentflow-occurrences.md` (taxonomy)

## Allowed files

- `.agentsflower/roles/`
- `.agentsflower/commands/`
- `.agentsflower/docs/ai-handoff-protocol.md`, `project-rules.md`,
  `typesafe.md`, `graft.md`, `release-validation.md`,
  `stage-revalidation.md`, `graft-integration-spec.md`
- `.agentsflower/README.md`

## Do not touch

- `GUIDE.md`, `GUIDE.ru.md`, `README.md` at repo root (T-277's scope),
  `.agentsflower/state/` (canonical memory), task files, code,
  remotes, pushes, deployment.
- Historical/planning docs (stage handoffs, roadmap, catalog, brief) -
  report them as historical in the Result, do not edit.
- `stage9-orchestration-handoff.md` (Stage 9 record - historical).

## Acceptance criteria

- [ ] L-01: Every live-instruction reference to the old `.agentflow`
  layout in scope resolves to `.agentsflower/`; no worker following the
  docs today hits a dead path.
- [ ] L-02: Historical records and intentional compat/migration notes
  are preserved unchanged (enumerated in the Result).
- [ ] L-03: The Result lists every changed line (file:line) for audit.
- [ ] L-04: `rg` sweep evidence in the Result proves no live ref remains.
- [ ] L-05: Dead `AGENTFLOW_GRAFT` enable-path corrected: graft.md:36 and
  graft-integration-spec.md:154,270 document `AGENTFLOW_GRAFT` as an
  opt-in that no code reads (verified: the only enable path is
  `agentsflower mcp --enable-graft-tools`, mcp_server.py:243). Make the
  docs truthful - either state the flag as the real enable path and
  remove/mark the env-var claim, or document it as not implemented.
  Docs only: do NOT wire the env var in code (outside scope; recorded
  as a candidate leaf).

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result

Outcome: completed
Change: 651e6f4c540e7923e8cff88a16c913b325c07015 on t-279-active-legacy-refs
Files:
- .agentsflower/docs/ai-handoff-protocol.md - line 318: stale `.agentflow`-era block-marker names `agentflow:begin`/`agentflow:end` corrected to `agentsflower:begin`/`agentsflower:end`
- .agentsflower/docs/graft.md - line 36: dead `AGENTFLOW_GRAFT=1` enable-path claim removed; `agentsflower mcp --enable-graft-tools` is now the only enable path named
- .agentsflower/docs/graft-integration-spec.md - lines 154-158: the launcher `AGENTFLOW_GRAFT=1` gate marked as never implemented (shipped opt-in named; run_task.py carries no graft gate); lines 272-276: "behind `AGENTFLOW_GRAFT`" corrected to the shipped opt-in, env var marked not implemented
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> fail (719 ran / 1 failed / 6 skipped): test_worker_watchdog.WorkerWatchdogTests.test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease, "managed descendant survived the watchdog". Pre-existing on this machine: identical failure reproduced (a) at base cdd0683 in a pristine `git archive` extraction, (b) on the single test in isolation, (c) with a fully stripped environment - 3 reproductions. A docs-only diff cannot cause it; the managed-tree kill path is run_task.py (outside Allowed files).
- `git diff --check` -> pass (clean on cdd0683..651e6f4)
Criteria:
- L-01: pass - sweep (grep -rn equivalent of the pinned rg command; rg is not installed on this host) finds zero `.agentflow` refs in roles/, commands/, every live docs file and .agentsflower/README.md; the non-dotted `.agentflow`-era marker names at protocol.md:318 (invisible to the literal regex) were also corrected
- L-02: pass - all 25 swept `.agentflow` hits preserved verbatim, enumerated under Kept lines
- L-03: pass - every changed line listed under Changed lines
- L-04: pass - sweep evidence reproduced below; the identical 25-hit set exists at contract commit 88b02b0, so live files were already clean of literal `.agentflow` refs - only the non-sweep items (marker names, AGENTFLOW_GRAFT claims) remained and are now fixed
- L-05: pass - all three pinned sites made truthful. graft.md:36 names only the real flag. spec:154-158 and :272-276 mark `AGENTFLOW_GRAFT` not implemented and name `agentsflower mcp --enable-graft-tools`. Verified no code reads the var: repo-wide `grep -rln AGENTFLOW_GRAFT` (excl. .git) hits only the two "not implemented" annotations and the historical T-116 task file; mcp_server.py:243 confirms --enable-graft-tools is the only enable path; run_task.py has zero graft references
Question or reason: Orchestrator decision (2026-11-13, per worker's request and the T-254 environmental-defect precedent): outcome recorded `completed` - all criteria L-01..L-05 pass and the artifact is committed; the whole-suite Check fails intermittently on this host on a PRE-EXISTING watchdog defect (managed descendant survives kill_tree; reproduced at base cdd0683 in a pristine archive and on live main, unrelated to this docs-only diff). The watchdog fix is dispatched as T-350 (diagnose) + T-351 (fix); this task's accept re-verifies the suite honestly once the fix lands. Original worker record: every `## Checks` command must pass for verify, and the unittest suite fails deterministically on this host on a pre-existing watchdog defect unrelated to the docs change; the fix needs run_task.py/test changes outside Allowed files. Orchestrator decision needed: accept the docs diff with the pre-existing failure (or verify on a host where the suite passes - the POSIX kill path may not share the defect), or dispatch a dedicated fix task for the watchdog managed-tree kill first.

Changed lines:
- .agentsflower/docs/ai-handoff-protocol.md:318 - `agentflow:begin`/`agentflow:end` -> `agentsflower:begin`/`agentsflower:end`. The new names are the live markers: install.py:113-116 (BEGIN/END/GBEGIN/GEND vs LEGACY_* compat constants), AGENTS.md:5,17, CLAUDE.md:3,10, .gitignore:8,13.
- .agentsflower/docs/graft.md:36 - `(`agentsflower mcp --enable-graft-tools` or `AGENTFLOW_GRAFT=1`)` -> `(`agentsflower mcp --enable-graft-tools`)`.
- .agentsflower/docs/graft-integration-spec.md:154-158 - `gated on `AGENTFLOW_GRAFT=1` and a resolved binary ... Workers without the flag` -> `gated on the graft opt-in and a resolved binary (the `AGENTFLOW_GRAFT=1` gate named here was never implemented - the shipped opt-in is `agentsflower mcp --enable-graft-tools`; no launcher gate exists yet) ... Workers without the opt-in`.
- .agentsflower/docs/graft-integration-spec.md:272-276 - `behind `AGENTFLOW_GRAFT`;` -> `behind the graft opt-in (shipped as `agentsflower mcp --enable-graft-tools`; the `AGENTFLOW_GRAFT` env var is not implemented);`.

Kept lines (swept `.agentflow` hits, per pinned rules):
- .agentsflower/docs/stage9-orchestration-handoff.md:52 - keep-list rule 2 (Stage 9 record, historical)
- .agentsflower/docs/stage-revalidation.md:4,15,18 - keep-list rule 2 (documents the `.agentflow/` -> `.agentsflower/` layout change on purpose; kept verbatim)
- .agentsflower/docs/skills-ecosystem-catalog.md:5 - keep-list rule 2
- .agentsflower/docs/skills-implementation-roadmap.md:13,39,74,85,143,170 - keep-list rule 2
- .agentsflower/docs/agentflow-production-roadmap.txt:26,38,39,47,50,52,63,68,76,85,88,92,111,118 - planning doc kept under Do-not-touch ("Historical/planning docs (stage handoffs, roadmap, catalog, brief) - report them as historical"); also outside Allowed files. Not in the literal rule-2 file list - classification flagged for orchestrator confirmation.
- Keep-listed docs verified to contain zero hits: stage10-functional-repair-brief.md, improvement-plan.md, project-plan.md, release-validation.md - nothing kept, nothing changed

Non-sweep `agentflow` occurrences in Allowed files, verified correct (kept; not layout refs):
- roles/tool-routing.md:15,38,42,44 and roles/tester.md:14,16 - `AGENTFLOW_*` environment-variable names; real identifiers in `.agentsflower/tools/` (33 vars verified)
- docs/graft-integration-spec.md:125 - `agentflow_*` tool names; real MCP identifiers in tools/mcp_server.py (`agentflow_status`, `agentflow_get_task`, `agentflow_run_gate`, `agentflow_query_ledger`, `agentflow_accept_task`)
- `AgentFlow` product name and `E:\Projects\AgentFlow\...` filesystem paths in protocol.md, project-rules.md, typesafe.md, release-validation.md - correct names, not layout refs
- release-validation.md:95 - `github.com/vcherstar/AgentFlow` repository URL, not a layout path
- tasks/T-116-graft-architecture-spike.md:70 - `AGENTFLOW_GRAFT` in a completed task's Result; task files are Do-not-touch, historical record

Sweep evidence (rg is not installed on this host; `grep -rn` with the same pattern and scope used - identical semantics):
- `grep -rn '\.agentflow' .agentsflower/roles .agentsflower/commands .agentsflower/docs` -> 25 hits, all inside the historical/planning files enumerated above; 0 in roles/, commands/, and every live docs file
- `grep -n '\.agentflow\|AGENTFLOW_GRAFT' .agentsflower/README.md` -> 0 hits
- `grep -rln 'AGENTFLOW_GRAFT' . --exclude-dir=.git` -> only graft-integration-spec.md (the two "not implemented" annotations) and tasks/T-116 (historical)

Recovery note: attempt 3 continued from attempt 2's commit 2bd6ea6 (protocol marker fix) and its already-written Result; that Result predated the L-05 doc fixes and claimed a suite pass that does not reproduce on this host. This attempt added the graft docs corrections, re-verified everything, and reports the honest check status.

Found, not fixed:
- test_worker_watchdog ...test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease fails deterministically on this Windows host: the watchdog's managed-tree kill (run_task.py kill_tree: taskkill /T + per-member identity kill + job terminate) leaves the worker's spawned descendant alive. Reproduced at base cdd0683 in a pristine checkout and with a stripped env; deterministic (~32 s). Fix is in `.agentsflower/tools/run_task.py`/`tests/` - outside Allowed files; candidate for a dedicated task.
- `.agentflow`/`agentflow` strings inside `.agentsflower/tools/` and `.agentsflower/tests/` are intentional legacy-layout identifiers and compat fixtures (per the T-231 taxonomy); outside Allowed files
- Root entry points are outside this task's scope (T-277); AGENTS.md/CLAUDE.md already use `agentsflower:` markers
- `rg` is not on PATH on this host; the pinned sweep was run as the `grep -rn` equivalent - flagged in case verify re-runs the literal `rg` command

Proposed memory updates:
- Project rules make a protocol edit trigger a CHANGELOG entry, `.agentsflower/VERSION` bump, and dated decisions.md note; all three are outside this task's Allowed files (decisions.md is Canonical Memory). Orchestrator to decide whether the corrections need the bump or ride the next template release.
- Candidate known-issues entry: the T-072 watchdog managed-tree kill does not reach a worker's spawned descendant on this Windows 10 host - deterministic, pre-existing at cdd0683; a `## Checks` blocker for any task verified on this machine.
- To remove the keep-list ambiguity for `agentflow-production-roadmap.txt`, consider marking it explicitly historical/archived in a future task.
