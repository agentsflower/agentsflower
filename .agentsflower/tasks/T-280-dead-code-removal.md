# T-280: Confirmed dead code removal (F23a)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-280-dead-code-removal
Worktree: E:/Projects/AgentFlow/worktrees/t-280-dead-code-removal
Resume: none

## Goal

Remove only PROVEN-dead code in `local_adapter.py`, `failover.py` and the Studio UI (unreferenced `check_port`, orphan imports/vars, duplicate probe paths): each removal must be backed by an actual consumer search listed in the Result. Anything with a live consumer stays.

## Read first

- `.agentsflower/tools/local_adapter.py`, `failover.py`
- `.agentsflower/studio/studio.js`
- grep/graft consumer evidence (record in Result)

## Allowed files

- `.agentsflower/tools/local_adapter.py`
- `.agentsflower/tools/failover.py`
- `.agentsflower/studio/studio.js`
- `.agentsflower/tests/test_local_adapter.py`
- `.agentsflower/tests/test_failover.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] D-01: Every removed symbol has a consumer-search proof in the Result (0 live callers).
- [ ] D-02: No symbol with any live consumer is touched.
- [ ] D-03: Probe/failover behavior identical before/after (suite green).
- [ ] D-04: Regression coverage still executes nonzero cases post-removal.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: 689600495e5ac4897cf5d894d028b0bd834a42fb on t-280-dead-code-removal
Files:
- .agentsflower/tools/local_adapter.py - removed `check_port` (0 callers), now-orphaned `import socket` and never-referenced `import urllib.error`, three unread `chat_path` fields in DEFAULT_RUNTIMES; `probe` command no longer probes all runtimes a second time for the best-model pick - it passes the already-probed model list to `select_best_coding_model` (same idiom as failover.py status)
- .agentsflower/tools/failover.py - removed `import limit_detection` (never referenced in the module)
- .agentsflower/studio/studio.js - removed `syncCriteriaFromDOM` and `invalidateTreeCache` (0 callers each)
- .agentsflower/tests/test_local_adapter.py - new regression test `test_probe_command_probes_runtimes_once` (failed at 2 probe calls before the fix, passes at 1 after); `import io` became used by it, `redirect_stdout` added

Consumer-search proof (0 live callers for every removal):
- `check_port`: `grep -rn "check_port" . --include="*.py" --include="*.js" --include="*.md" --include="*.ps1" --include="*.sh"` -> only the definition in local_adapter.py plus docs/task mentions (stage10 brief, coverage map, this Task File); no code caller
- `import socket` / `import urllib.error`: `grep -n "socket" .agentsflower/tools/local_adapter.py` -> socket used only inside `check_port`; `grep -n "urllib"` -> only `urllib.request` referenced
- `chat_path`: `grep -rn "chat_path" .agentsflower/ --include="*.py" --include="*.js"` -> only the 3 declarations; `chat_completion` hardcodes `/api/chat` and `/v1/chat/completions`
- `import limit_detection`: `grep -rn "limit_detection" .agentsflower/tools/failover.py` -> only the import line; `grep -rn "limit_detection" .agentsflower/tests/` -> no test patches `failover.limit_detection` (real consumers run_task.py/tick.py/quota_groups tests import it directly)
- `syncCriteriaFromDOM`, `invalidateTreeCache`: declared-name scan of studio.js found exactly 1 occurrence each (the declaration); `grep -rn` in .agentsflower/tests/ -> 0 references; `state.criteria` is maintained by the `input` listener + `removeCriterion`, `state.treeCache` is still read/written by `fetchTree`
- duplicate probe path: `main()` `probe` branch called `probe_all_runtimes()` then `select_best_coding_model()` which re-entered `get_available_models()` -> `probe_all_runtimes()`; the new test asserts the probe mock's call_count is 1

Left untouched (live consumers):
- `get_available_models` - called by `select_best_coding_model` (local_adapter.py) and relied on by the `chat` path and failover resolve fallback
- `select_best_coding_model(models=None)` default probe - live callers: `chat` command, failover.resolve_failover_candidate emergency fallback (pinned by test_local_fallback_when_cloud_is_exhausted / test_empty_catalog_degrades_honestly), studio.py:3869
- `transfer_session_context` - live consumer test_transfer_session_context_preserves_and_annotates
- `chat_completion` - live callers: `chat` command, studio.py:3886, test_studio.py fake seam
- `FAILOVER_TIERS`, `_cloud_candidate_state`, `probe_runtime`, `probe_all_runtimes` - live callers in failover.get_failover_status / tests

Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (833 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass

Criteria:
- D-01: pass - each removal has a consumer-search command + result listed above showing 0 live callers
- D-02: pass - every symbol with a live consumer stayed; the untouched list names the consumers
- D-03: pass - suite green (833/0 failed); `probe` output identical (best model computed from the same probe result, just not re-fetched); failover behavior unchanged (only an unread import removed)
- D-04: pass - 833 tests execute post-removal including new test_probe_command_probes_runtimes_once and the unchanged failover/local-adapter regression cases

Found, not fixed:
- `state.treeCache` in studio.js is never invalidated (the removed `invalidateTreeCache` was already dead, so behavior is unchanged): cached tree entries persist across project data changes; possible stale-tree issue worth a separate task if observed
- `chat_completion` hardcodes chat paths instead of reading runtime config - now consistent with DEFAULT_RUNTIMES carrying only read fields, but a future task could reintroduce a configured path if a runtime needs a nonstandard endpoint

Proposed memory updates:
- none
