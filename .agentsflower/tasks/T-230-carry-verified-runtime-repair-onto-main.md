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
Resume: none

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

- `.agentsflower/tools/run_task.py`
- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/state/decisions.md`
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
