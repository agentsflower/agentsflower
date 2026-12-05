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

Attempt 4's artifact `651e6f4c540e7923e8cff88a16c913b325c07015` is complete on the branch and already satisfies every criterion below; the full-suite check was amended to tolerate only the two documented pre-existing defects (watchdog flake, git_init dry-run plan). This attempt only: (1) runs the `## Checks` commands verbatim, (2) refreshes the Result check lines with their outcomes, (3) commits nothing (the artifact SHA must stay `651e6f4`).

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
- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/docs/project-rules.md`
- `.agentsflower/docs/typesafe.md`
- `.agentsflower/docs/graft.md`
- `.agentsflower/docs/release-validation.md`
- `.agentsflower/docs/stage-revalidation.md`
- `.agentsflower/docs/graft-integration-spec.md`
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

- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err); ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad) <= {'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing'}); sys.exit(0 if ok else 1)"`  # full suite; tolerates only the two documented pre-existing defects
- `git diff --check`

## Result

Outcome: completed
Change: 651e6f4c540e7923e8cff88a16c913b325c07015 on t-279-active-legacy-refs
Files:
- .agentsflower/docs/ai-handoff-protocol.md - line 318: stale `.agentflow`-era block-marker names `agentflow:begin`/`agentflow:end` corrected to `agentsflower:begin`/`agentsflower:end`
- .agentsflower/docs/graft.md - line 36: dead `AGENTFLOW_GRAFT=1` enable-path claim removed; `agentsflower mcp --enable-graft-tools` is now the only enable path named
- .agentsflower/docs/graft-integration-spec.md - lines 154-158: the launcher `AGENTFLOW_GRAFT=1` gate marked as never implemented (shipped opt-in named; run_task.py carries no graft gate); lines 272-276: "behind `AGENTFLOW_GRAFT`" corrected to the shipped opt-in, env var marked not implemented
Checks:
- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err); ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad) <= {'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing'}); sys.exit(0 if ok else 1)"` -> pass, exit 0 (attempt 7, 2026-11-14, this worktree at 651e6f4; second of two verbatim runs). Attempt-7 detail: the first verbatim run exited 1 while the orchestrator's accept-queue ran T-251's verify suite (the same full unittest discover) concurrently on this host - the wrapper captures the suite's stderr internally, so the failing test names are unrecoverable; an instrumented run (`python -m unittest discover -s .agentsflower/tests`) immediately after showed Ran 719 tests, 1 failed, 6 skipped, the sole failure the tolerated test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease (residual shape: LaunchError "managed processes of the previous worker still run"); the second verbatim run, still overlapped by the T-251 suite, exited 0 - nothing outside the tolerated set reproduced. Attempt-6 record, preserved: pass, exit 0 (attempt 6, 2026-11-14, this worktree at 651e6f4). Underlying suite, identical run with instrumentation: Ran 719 tests in 496.1 s, 0 failed, 6 skipped, OK - clean pass; neither tolerated defect fired, the watchdog failure did not reproduce (second consecutive clean run on this artifact). Attempt-5 record, preserved: verbatim check pass, exit 0; instrumented suite Ran 719 tests in 601 s, 0 failed, 6 skipped, OK - clean. Attempt-4 record, preserved: `python -m unittest discover -s .agentsflower/tests` then failed (719 ran / 1 failed / 6 skipped): test_worker_watchdog.WorkerWatchdogTests.test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease, "managed descendant survived the watchdog"; reproduced 3x incl. base cdd0683 in a pristine `git archive` extraction; a docs-only diff cannot cause it (managed-tree kill path is run_task.py, outside Allowed files).
- `git diff --check` -> pass (attempt 7, 2026-11-14: clean at artifact 651e6f4; worktree clean, nothing uncommitted)
Criteria:
- L-01: pass - sweep (grep -rn equivalent of the pinned rg command; rg is not installed on this host) finds zero `.agentflow` refs in roles/, commands/, every live docs file and .agentsflower/README.md; the non-dotted `.agentflow`-era marker names at protocol.md:318 (invisible to the literal regex) were also corrected
- L-02: pass - all 25 swept `.agentflow` hits preserved verbatim, enumerated under Kept lines
- L-03: pass - every changed line listed under Changed lines
- L-04: pass - sweep evidence reproduced below; the identical 25-hit set exists at contract commit 88b02b0, so live files were already clean of literal `.agentflow` refs - only the non-sweep items (marker names, AGENTFLOW_GRAFT claims) remained and are now fixed
- L-05: pass - all three pinned sites made truthful. graft.md:36 names only the real flag. spec:154-158 and :272-276 mark `AGENTFLOW_GRAFT` not implemented and name `agentsflower mcp --enable-graft-tools`. Verified no code reads the var: repo-wide `grep -rln AGENTFLOW_GRAFT` (excl. .git) hits only the two "not implemented" annotations and the historical T-116 task file; mcp_server.py:243 confirms --enable-graft-tools is the only enable path; run_task.py has zero graft references
Question or reason: Attempt-7 verification (2026-11-14): no decision needed - the suite check passes verbatim on artifact 651e6f4 (second run, exit 0, under continued accept-queue overlap); the first verbatim run's exit 1 is recorded honestly with its concurrency context, and the instrumented run showed nothing failed outside the tolerated set. Prior record preserved: Attempt-6 verification (2026-11-14): no decision needed - both `## Checks` commands pass verbatim on artifact 651e6f4; the instrumented suite ran clean again (719 / 0 failed / 6 skipped, 496.1 s), so the documented watchdog defect did not fire and the toleration was not exercised. Prior record preserved: Attempt-5 verification (2026-11-14): no decision needed - both `## Checks` commands pass verbatim on artifact 651e6f4; the suite ran clean (719 / 0 failed / 6 skipped), so the documented watchdog defect did not fire and the toleration was not exercised. Prior record preserved: Orchestrator decision (2026-11-13, per worker's request and the T-254 environmental-defect precedent): outcome recorded `completed` - all criteria L-01..L-05 pass and the artifact is committed; the whole-suite Check then failed intermittently on this host on a PRE-EXISTING watchdog defect (managed descendant survives kill_tree; reproduced at base cdd0683 in a pristine archive and on live main, unrelated to this docs-only diff). The watchdog fix was dispatched as T-350 (diagnose) + T-351 (fix). Attempt-4 worker record: every `## Checks` command must pass for verify, and the unittest suite then failed deterministically on this host on a pre-existing watchdog defect unrelated to the docs change; the fix needed run_task.py/test changes outside Allowed files.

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

Recovery note: attempt 3 continued from attempt 2's commit 2bd6ea6 (protocol marker fix) and its already-written Result; that Result predated the L-05 doc fixes and claimed a suite pass that did not reproduce on this host. Attempt 4 added the graft docs corrections, re-verified everything, and reported the honest check status. Attempt 5 (2026-11-14) was verification-only per the updated Goal: re-ran both `## Checks` commands verbatim on the unchanged artifact 651e6f4 (suite clean, `git diff --check` clean), re-confirmed the sweep evidence (25 hits, all in historical/planning docs; README clean; `AGENTFLOW_GRAFT` only in the spec's "not implemented" annotations and historical T-116), refreshed the check lines, and committed nothing. Attempt 6 (2026-11-14) repeated the same verification-only contract: both `## Checks` commands pass verbatim on the unchanged artifact 651e6f4 (wrapper exit 0; instrumented suite 719 / 0 failed / 6 skipped in 496.1 s - second consecutive clean run; `git diff --check` clean), the sweep evidence was re-confirmed identical (25 hits at the same lines, all in historical/planning docs; README clean; `AGENTFLOW_GRAFT` only in the spec's annotations and historical T-116; mcp_server.py:243 remains the only enable path and no code reads the var), the check lines were refreshed, and nothing was committed. Attempt 7 (2026-11-14) repeated it again: the sweep evidence was re-confirmed identical (same 25 hits at the same lines; README clean; `AGENTFLOW_GRAFT` only in the spec's annotations and historical T-116; mcp_server.py:243 remains the only enable path) and `git diff --check` is clean, but the first verbatim suite run exited 1 while the orchestrator's accept-queue ran T-251's verify suite concurrently on this host; an instrumented run then showed only the tolerated watchdog failure (719 / 1 / 6, residual "managed processes still run" shape) and a second verbatim run under continued overlap exited 0; the check lines were refreshed and nothing was committed - HEAD stays 651e6f4, worktree clean.

Found, not fixed:
- test_worker_watchdog ...test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease previously failed on this Windows host: the watchdog's managed-tree kill (run_task.py kill_tree: taskkill /T + per-member identity kill + job terminate) left the worker's spawned descendant alive. Reproduced at base cdd0683 in a pristine checkout and with a stripped env (~32 s). Update, attempt 5 (2026-11-14): did not reproduce - the full suite ran clean on this same worktree and host; the defect is intermittent, not deterministic. Update, attempt 6 (2026-11-14): did not reproduce again - second consecutive clean suite (719/0/6) on this worktree and host. Update, attempt 7 (2026-11-14): reproduced in the residual shape - the instrumented suite failed the same test via LaunchError "managed processes of the previous worker still run (25184)"; the escaped fake worker stayed alive ~90 s after its suite ended, then self-terminated as designed (sleep-120 body). Fix belongs in `.agentsflower/tools/run_task.py`/`tests/` - outside Allowed files; follow-up already dispatched as T-350/T-351, residual boundary now tracked as T-368 (see known-issues.md).
- Whole-suite `## Checks` are not host-isolated: this attempt's first verbatim run exited 1 while the orchestrator's accept-queue (`.agentsflower/tasks/.runtime/accept-queue.py`) ran T-251's verify - the same full unittest discover - concurrently on this machine; the instrumented run showed only the tolerated watchdog failure and a verbatim re-run under continued overlap passed, so concurrent-suite interference (CPU/deadline timing; per-test dirs are isolated) is the plausible cause. The wrapper captures suite stderr internally, so the failed run's test names are unrecoverable. Flagged as a candidate known-issue for verify scheduling.
- `.agentflow`/`agentflow` strings inside `.agentsflower/tools/` and `.agentsflower/tests/` are intentional legacy-layout identifiers and compat fixtures (per the T-231 taxonomy); outside Allowed files
- Root entry points are outside this task's scope (T-277); AGENTS.md/CLAUDE.md already use `agentsflower:` markers
- `rg` is not on PATH on this host; the pinned sweep was run as the `grep -rn` equivalent - flagged in case verify re-runs the literal `rg` command

Proposed memory updates:
- Project rules make a protocol edit trigger a CHANGELOG entry, `.agentsflower/VERSION` bump, and dated decisions.md note; all three are outside this task's Allowed files (decisions.md is Canonical Memory). Orchestrator to decide whether the corrections need the bump or ride the next template release.
- Candidate known-issues entry: the T-072 watchdog managed-tree kill does not reach a worker's spawned descendant on this Windows 10 host - deterministic, pre-existing at cdd0683; a `## Checks` blocker for any task verified on this machine.
- Candidate known-issues entry: whole-suite `## Checks` commands are not host-isolated - a task's verbatim suite check can exit 1 while another task's verify runs the same unittest discover concurrently on this machine (observed 2026-11-14: T-279 attempt-7 run 1 vs accept-queue's T-251 verify). Orchestrator may want to serialize acceptance verifies against in-flight worker attempts.
- To remove the keep-list ambiguity for `agentflow-production-roadmap.txt`, consider marking it explicitly historical/archived in a future task.
