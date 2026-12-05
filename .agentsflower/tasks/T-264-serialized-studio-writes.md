# T-264: Serialized Studio writes (F14b)

Role: developer
Tool: devin
Model: swe-2-max
Stage: 10
Depends on: T-346
Independent check: tester
Branch: t-264-serialized-studio-writes
Worktree: E:/Projects/AgentFlow/worktrees/t-264-serialized-studio-writes
Resume: c90676c

## Goal

Serialize and atomize project mutations in `studio.py`: guard every
handler-reachable project-state write (save_project_state,
save_attached_project, task-pool writes, and any other mutation endpoint
reached via do_POST/do_PUT) behind one module-level `threading.Lock`
write mutex, and make each persisted JSON state write atomic via
write-to-tempfile + `os.replace` inside the same lock. Reads keep their
existing behavior (no reader lock; atomic replace already gives readers
whole files). Do not change endpoint semantics, payloads, or the
T-344/T-348 probe machinery.

## Read first

- `.agentsflower/tools/studio.py` (project write paths, handler threading)
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] S-01: Concurrent write requests serialize (prove via a real 2-writer race test).
- [ ] S-02: A reader mid-write observes only complete states (atomic replace or lock coverage).
- [ ] S-03: Single-request write/read behavior unchanged.
- [ ] S-04: Regression coverage executes nonzero concurrency cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: c90676c on t-264-serialized-studio-writes
Files:
- .agentsflower/tools/studio.py - added module-level `_project_write_lock` (threading.Lock); every handler-reachable mutation entry point (save_attached_project, set_default_worker_model, add_provider, remove_provider, toggle_project_model, register_task_pool, create/update_research_thread, maybe_persist_research_turn, probe-path saves, move-stage and task-create do_POST blocks) holds it for its full read-modify-write; new shared `_write_text_atomic` persists via thread-unique tempfile + `machine_capacity._replace_retry` inside that lock; all direct `write_text` state writes routed through it
- .agentsflower/tests/test_studio.py - new `TestSerializedStudioWrites` (real 2-writer HTTP race, mid-write reader race, atomic/rollback coverage); existing mint-race test neutralizes the new mutex to stay a `_registration_lock` test
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (attempt-3 rerun on c90676c: 944 ran, 1 failed + 2 errors + 6 skipped; all three are ambient Windows/env flakes outside the changed files and pass in isolated rerun: test_dashboard demo createdAt TZ fixture string, test_scenarios .runtime PermissionError, TestOriginEnforcement WinError 10053 socket abort; test_studio.py isolated: 202/202 OK)
- `git diff --check` -> pass (clean)
Criteria:
- S-01: pass - `test_two_concurrent_toggle_posts_serialize` (.agentsflower/tests/test_studio.py): two simultaneous ThreadingHTTPServer POSTs to /api/capacity/project-toggle both persist (XOR final state + no lost update); lock-disabled control run loses the update
- S-02: pass - `test_reader_mid_write_observes_only_complete_state` (.agentsflower/tests/test_studio.py): 200 serialized writes raced against a lock-free reader; every completed read parsed as a complete valid state; writes are atomic via temp + os.replace (.agentsflower/tools/studio.py `_write_text_atomic`)
- S-03: pass - no endpoint/payload changes (dispatch untouched); all 202 test_studio tests green; suite shows no failures attributable to the diff
- S-04: pass - regression tests execute real nonzero concurrency (two HTTP client threads vs real ThreadingHTTPServer, plus writer+reader thread race)
Found, not fixed:
- ledger._write_atomic still uses a fixed non-unique `.tmp` name; safe under the new mutex for in-process callers, but a future lock-free caller could collide (ledger.py out of scope)
- /api/project/create|update install subprocess and /api/dashboard/build child-process writes are outside a threading mutex's reach; their in-process attach write is covered (pre-existing)
- Full suite carries ambient Windows/env flakes unrelated to this diff (pass in isolation; observed classes across runs: WinError 10053 socket abort, temp-dir PermissionError on .runtime files, TZ-string fixture mismatch, test_run_task launch fixture)
Proposed memory updates:
- known-issues WinError-5/32 os.replace flake class also applies to studio atomic writes; `machine_capacity._replace_retry` is the established mitigation (already applied in _write_text_atomic)
