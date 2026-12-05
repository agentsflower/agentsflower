# T-447: Review serialized Studio writes (review tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-264
Independent check: none
Branch: t-447-review-t264
Worktree: E:/Projects/AgentFlow/worktrees/t-447-review-t264
Resume: none
Verifies: T-264 @ c90676c918aaff0c1ce37405dcc973fcfc33af57

## Goal

Independently review T-264 artifact c90676c918aaff0c1ce37405dcc973fcfc33af57 by checklist: (1) `git show
c90676c918aaff0c1ce37405dcc973fcfc33af57` - every handler-reachable project-state mutation holds the single
module-level `_project_write_lock` for its full read-modify-write; (2) every persisted JSON state write goes
through `_write_text_atomic` (unique tempfile + `os.replace` with retry) inside that lock; (3) reads are unchanged
(no reader lock; atomic replace gives readers whole files) and endpoint semantics, payloads and the T-344/T-348
probe machinery are untouched; (4) the new tests are discriminating (would fail pre-lock); (5) run the task's
Checks in a disposable checkout and record results.

## Read first

- `.agentsflower/tasks/T-264-serialized-studio-writes.md` (contract under test, Result at c90676c918aaff0c1ce37405dcc973fcfc33af57)
- `.agentsflower/tools/studio.py` (`_project_write_lock`, `_write_text_atomic`, all do_POST/do_PUT mutation paths)
- `.agentsflower/tests/test_studio.py` (`TestSerializedStudioWrites`, neutralized mint-race test)

## Allowed files

- `.agentsflower/tasks/.runtime/T-447.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of c90676c918aaff0c1ce37405dcc973fcfc33af57)

## Acceptance criteria

- R-01: [review] every handler-reachable project-state mutation entry point (save_attached_project, set_default_worker_model, add_provider, remove_provider, toggle_project_model, register_task_pool, research-thread writes, probe-path saves, move-stage and task-create do_POST blocks) holds `_project_write_lock` for its full read-modify-write; enumerate the do_POST/do_PUT paths and confirm none mutates project state outside the lock
- R-02: [review] every persisted JSON state write on those paths goes through `_write_text_atomic` - thread-unique tempfile + `os.replace` with retry - inside the lock; no direct `write_text` state write remains outside it
- R-03: [review] reads keep existing behavior (no reader lock added); endpoint semantics, payloads and the T-344/T-348 probe machinery are unchanged
- R-04: [review] the new `TestSerializedStudioWrites` tests are discriminating (run them against a pre-lock base or the lock-disabled control to show they fail); only the two Allowed files changed; suite clean at c90676c918aaff0c1ce37405dcc973fcfc33af57

## Result
Outcome: completed
Verdict: partial
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (run 1: 202 ran, 1 ambient WinError-10053 socket abort in TestHostEnforcement.test_post_foreign_host_refused_before_mutation - passes in isolated rerun; run 2: 202/202 OK; evidence: .agentsflower/tasks/.runtime/T-447.evidence/test_studio-suite.log)
Criteria:
- R-01: partial - all enumerated mutation entry points hold `_project_write_lock` for their full read-modify-write except the two probe paths. Locked correctly: save_attached_project (studio.py:92), register_task_pool (:1172, plus `_registration_lock`, consistent order), set_default_worker_model (:3204), add_provider (:3446), remove_provider (:3465), toggle_project_model (:3487), create_research_thread (:3773), update_research_thread (:3794), maybe_persist_research_turn (:3837), move-stage do_POST (:4754), task-create do_POST (:4854). Gap: `_provider_probe` (:3064) and `probe_capacity` (:3164) lock only `save_project_state` while `load_project_state` runs at function entry (:3029, :3110); a mutation committed during a live probe is clobbered by the probe's stale whole-state save (pre-existing; narrowed, not eliminated). No other do_POST mutation outside the lock (no do_PUT exists; install.py/build.py/ledger.py child-process writes cannot be covered by a threading mutex). Reading note: pass if "probe-path saves" means only the save call must sit inside the lock.
- R-02: pass - every persisted JSON state write routes `_write_json` -> `_write_text_atomic` (thread-unique temp `name.<pid>.<tid>.tmp` + `machine_capacity._replace_retry` = os.replace with bounded WinError-5/32 retry) inside the lock; the only surviving `write_text` on a state path is the temp write inside `_write_text_atomic` itself (:3259). Ledger markdown writes use `ledger._write_atomic` (own temp+os.replace) under the caller-held lock; task .md writes go through `_write_text_atomic` (:1481, :4855).
- R-03: pass - no reader lock added (get_attached_projects, load_project_state/secrets, load_research_thread, project_state_view unchanged and never acquire the lock); endpoint dispatch, status codes and payload shapes identical - returns merely moved inside `with` blocks; T-344/T-348 probe machinery (`_capacity_probe_lock`, `_platform_probe_cache`, TTL, leader/fan-in, `_single_platform_probe`) unchanged apart from the locked save. Cosmetic delta: research-*.json and attached_projects.json now carry a trailing newline via _write_json.
- R-04: pass - discriminating tests: `test_two_concurrent_toggle_posts_serialize` embeds a lock-disabled control leg asserting a lost update (XOR flags) plus a locked leg asserting both persist (both verified in the green run); `test_reader_mid_write_observes_only_complete_state` fails with a torn-read JSONDecodeError when `_write_text_atomic` is swapped for plain write_text at runtime (evidence: .agentsflower/tasks/.runtime/T-447.evidence/discrimination-reader.log, runner: .agentsflower/tasks/.runtime/T-447.evidence/discrimination_check.py); `git show --stat c90676c` lists only the two Allowed files; suite 202/202 OK at c90676c.
New defects (outside the task):
- Probe-path stale-snapshot clobber (see R-01): `_provider_probe`/`probe_capacity` persist a state dict loaded before the lock; a concurrent toggle/add/remove committed mid-probe can be silently reverted when a dirty probe saves. Would need a re-read-and-merge inside the lock. Not introduced by c90676c.
Cannot verify, needs:
- none
Proposed memory updates:
- none
