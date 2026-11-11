# T-230: Carry the verified runtime and distribution repair onto current main

Role: developer
Tool: devin
Model: swe-2-max, effort=max
Stage: 9
Depends on: none
Independent check: none - T-229 already verified the content at
d6b4e759c0e1b25e3310500b1374d09c43455051 (Verdict: pass, V-01..V-07)
Branch: t-230-carry-verified-runtime-repair-onto-main
Worktree: E:/Projects/AgentFlow/worktrees/t-230-carry-verified-runtime-repair-onto-main
Resume: 478ba0d269db9836ccfecb361c544133d9065dc8

## Goal

Merge-only carrier task per the protocol's stale-branch successor rule.
T-225's artifact d6b4e75 was independently verified and is ready to land, but
its branch predates the T-227 merge on main; `git merge-tree` reports content
conflicts in four files. Branch from current main, merge
`t-225-complete-runtime-and-distribution-repair`, resolve the conflicts so
BOTH sides' changes survive, and land the union. Change nothing else - no
new behaviour, no extra edits, no re-implementation.

## Read first

- `E:/Projects/AgentFlow/code/.agentsflower/tasks/T-225-complete-runtime-and-distribution-repair.md`
- `E:/Projects/AgentFlow/code/.agentsflower/tasks/T-227-remove-task-time-limits.md`
- `.agentsflower/tools/run_task.py` (both sides)
- `.agentsflower/state/decisions.md`
- `CHANGELOG.md`

## Allowed files

The carrier's diff is exactly T-225's change set plus the conflict
resolutions, so its scope is T-225's Allowed list:

- `.agentsflower/tools/`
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
- `.agentsflower/state/decisions.md`
- `.agentsflower/VERSION`
- `README.md`
- `GUIDE.md`
- `GUIDE.ru.md`
- `RELEASE_NOTES.md`
- `MANIFEST.in`
- `.github/workflows/ci.yml`
- `AGENTS.md`
- `CLAUDE.md`
- `CHANGELOG.md`

## Do not touch

- Everything else. The merge may carry T-225's 60 files in, but your own
  resolution edits are confined to the four conflicted files above.
- `.agentsflower/state/tasks.md`, other state files, task files, remotes,
  pushes, deployment.

## Conflict ownership guide

- `.agentsflower/tools/run_task.py`: keep T-227's unlimited-default time
  machinery (workerTimeout/deadline JSON null for unbounded attempts,
  `run_logged(..., timeout=None)`, watchdog reports+skips explicit-null
  records, bounded `startedAt +` fallback for legacy records, opt-in positive
  `AGENTFLOW_WORKER_TIMEOUT`/`AGENTFLOW_TASK_TIMEOUT`) AND T-225's changes
  (concrete model/effort probe, exit-0 error-payload rejection,
  LaunchError.kind classification, managed-tree identity snapshot +
  identity-verified descendant sweep + lease release, layout-aware recovery
  command, docstring/printed-command path repairs).
- `.agentsflower/docs/ai-handoff-protocol.md`: keep T-227's
  unlimited-default/opt-in-bound wording in the Launching-workers section
  AND T-225's `.agentflow/` -> `.agentsflower/` canonical path sweep
  (deliberate legacy-layout references stay).
- `.agentsflower/state/decisions.md`: keep ALL dated entries - the T-227
  2.18.2 entry, the T-225 2.18.2 entry, and the Orchestrator's notes bullet
  additions.
- `CHANGELOG.md`: one coherent `## 2.18.2` entry covering BOTH scopes
  (time-limit removal AND the runtime/distribution repair), keeping both
  migration notes.

## Acceptance criteria

- [ ] M-01: `git merge --no-ff t-225-complete-runtime-and-distribution-repair`
  lands on current main with all four conflicts resolved so both sides'
  features survive; `git diff main...HEAD` before committing contains no
  conflict markers and no dropped hunk from either side.
- [ ] M-02: `run_task.py` post-merge contains BOTH T-227 markers
  (workerTimeout/deadline null persistence, watchdog skip of unbounded
  records, legacy bounded fallback) and T-225 markers (managed_tree
  snapshot, probe argv, LaunchError.kind, layout-aware recovery print).
- [ ] M-03: Docs/metadata in step: protocol unlimited wording, both dated
  decisions entries, combined 2.18.2 CHANGELOG with both migration notes;
  `.agentsflower/VERSION` stays 2.18.2.
- [ ] M-04: Full Checks green on the merged tree; `git diff --check` clean.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `python .agentsflower/tests/check_package.py`
- `python .agentsflower/tests/check_mcp.py`
- `git diff --check`

## Result
Outcome: completed
Change: 478ba0d269db9836ccfecb361c544133d9065dc8 on t-230-carry-verified-runtime-repair-onto-main
Files:
- .agentsflower/tools/run_task.py - conflict resolved: T-225's selected_effort probe helper kept together with T-227's bounded-fallback WORKER_TIMEOUT comment (the stale 'never unbounded' comment T-227 replaced stays replaced); both sides' machinery present (see M-02)
- .agentsflower/docs/ai-handoff-protocol.md - conflict resolved: T-227's unlimited-default/opt-in-bound wording in the Launching-workers items kept verbatim, with T-225's .agentflow/ -> .agentsflower/ canonical path sweep applied inside it (no deliberate legacy refs in the hunk)
- .agentsflower/state/decisions.md - all dated entries kept: the Orchestrator's notes bullet entry (from main), plus T-224, T-225, T-227 entries in task order after T-212
- CHANGELOG.md - one ## 2.18.2 entry covering both scopes: T-227's time-limit paragraph + bullets, then T-225's repair intro + bullets, then a single Migration paragraph carrying both notes' content
- (the merge itself carried T-225's other files unchanged; git diff main...HEAD = 59 files, .agentsflower/VERSION identical at 2.18.2 on both sides)
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (700 ran / 0 failed / 6 skipped - documented opt-ins: real platform CLI, real Task Scheduler, absent MCP SDK)
- `python .agentsflower/tests/check_package.py` -> pass (all checks passed)
- `python .agentsflower/tests/check_mcp.py` -> pass (all checks passed)
- `git diff --check` -> pass (clean; git diff main...HEAD --check also clean)
Criteria:
- M-01: pass - merge committed as 478ba0d with parents 62f5f18 (current main tip) and d6b4e759c0e1b25e3310500b1374d09c43455051 (the exact artifact T-229 verified); all four conflicts resolved for union; git diff main...HEAD scan found no conflict markers and per-parent diffs show no dropped hunk (decisions.md: 0 lines lost vs either parent; run_task.py/CHANGELOG/protocol: only lines each side deliberately rewrote or superseded)
- M-02: pass - run_task.py holds T-227 markers (workerTimeout/deadline null persistence at launch, attempt_unbounded, watchdog reports+skips unbounded records, legacy startedAt+bound fallback, run_logged timeout=None, opt-in positive AGENTFLOW_WORKER_TIMEOUT/AGENTFLOW_TASK_TIMEOUT) AND T-225 markers (managed_tree pre-kill identity snapshot + identity-verified survivor sweep + lease release, selected_effort/model probe argv, LaunchError.kind classification incl. kind='capacity', {FLOW_ROOT.name} layout-aware route.py recovery print, exit-0 error-payload rejection)
- M-03: pass - protocol keeps T-227's unlimited wording with .agentsflower paths; decisions.md keeps the Orchestrator notes entry and the T-224/T-225/T-227 dated entries; CHANGELOG ## 2.18.2 covers time-limit removal AND the runtime/distribution repair with both migration notes combined; .agentsflower/VERSION = 2.18.2
- M-04: pass - full Checks green on the merged tree (700 tests, 0 failures); git diff --check clean
Found, not fixed:
- nothing
Proposed memory updates:
- none (worker role writes no Canonical Memory)
