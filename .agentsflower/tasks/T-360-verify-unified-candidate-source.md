# T-360: Verify unified candidate source (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-354 @ 09e7cb259e887feb038e6013400c220a1311c3cc
Independent check: none - independent verifier

## Goal

Independently verify T-354's artifact at the exact SHA
`09e7cb259e887feb038e6013400c220a1311c3cc` in a fresh detached
checkout and session. T-354 added `shared_failover_candidates(cfg,
required_effort=None, complexity=None, role="developer",
avoid_tool=None, today=None)` to `.agentsflower/tools/route.py`
(after `admission_order`, ~line 243) plus
`SharedFailoverCandidatesTests` (4 tests) in
`.agentsflower/tests/test_route.py`.

Procedure, fixed: (1) read the diff and the Result's claims; (2)
confirm the function exists after `admission_order` and reads the
same inputs `admission_order`/`recommended_order` use (options
catalogue, prefer CLIs, recommended per-tier order, static_reason,
adequate_reason, cli_usable, machine_capacity.limit_until on each
option's quota_group) - cite the code, not the Result; (3) run the
new tests plus the pre-existing route tests; (4) confirm candidates
carry the named fields (option, tool, resolved model/effort/
resolved_tier, quota_group, usable_locally, held_state/held_until,
state, reason) and excluded carries honest reasons; (5) confirm no
existing caller was touched (pure addition).

Known-context note: the full unittest suite has a PRE-EXISTING
intermittent failure on this host
(`test_worker_watchdog...test_watchdog_enforces_the_persisted_deadline`
- a spawned descendant survives the watchdog; reproduced at base,
unrelated; fix tracked under T-351). If your Checks run hits it,
report it honestly as pre-existing and do NOT call it a pass; your
verdict weighs the criteria, not the suite.

## Acceptance criteria

- [ ] V-01: `shared_failover_candidates` exists after
  `admission_order` and is built from the same inputs (catalogue,
  prefer, recommended order, static/adequate reasons, cli_usable,
  machine_capacity.limit_until per quota_group) - verified in code.
- [ ] V-02: Candidates carry every named field including
  held_state/held_until/state and usable_locally; excluded carries
  per-option reasons; below-requirement and unsupported options are
  excluded or marked, never silently listed.
- [ ] V-03: A held quota group produces held state with held_until
  and usable_locally False (T-255 semantics via limit_until).
- [ ] V-04: SharedFailoverCandidatesTests (4 tests) and all
  pre-existing route tests pass at this SHA; pure addition - no
  existing behavior changed.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_route.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_route.py"` -> pass (20 passed / 0 failed: 16 RouteTests + 4 SharedFailoverCandidatesTests)
- `git diff --check` -> pass (clean worktree run is trivially empty; `git diff --check HEAD^ HEAD` also clean)
Criteria:
- V-01: pass - `shared_failover_candidates` at route.py:243, immediately after `admission_order` (route.py:228-240). Same inputs verified in code, not the Result: options catalogue cfg['options'] (:273), prefer CLIs + recommended per-tier order via `admission_order`/`recommended_order` (:233-234), `static_reason`+`adequate_reason` (:274), `cli_usable` (:284), `machine_capacity.limit_until(tool, quota_group)` (:282, identical to `live_reason` :147). Evidence: .agentsflower/tasks/.runtime/T-360.evidence/T-360.shared_failover_candidates_src.txt .agentsflower/tasks/.runtime/T-360.evidence/T-360.commit_diff.patch
- V-02: pass - every named field present on candidates: option, tool, model, effort, resolved_tier, quota_group, usable_locally, held_state, held_until, state, reason (route.py:285-292). `excluded` is {name: reason}; below-requirement ("needs effort >= high; this option reaches only medium") and window-expired ("until 2026-10-17 has passed") options never appear in candidates on a live run of the real model-options.json. No-executable tools stay listed but marked usable_locally=False, state 'missing'. Evidence: .agentsflower/tasks/.runtime/T-360.evidence/T-360.live_run.txt
- V-03: pass - a limit_until end on the option's quota group yields held_state 'held', held_until UTC stamp, usable_locally False, state 'held', reason 'limited until ...' (route.py:282-292); asserted by the passing test_held_and_missing_states_are_honest. Evidence: .agentsflower/tasks/.runtime/T-360.evidence/T-360.test_route_verbose.txt
- V-04: pass - all 4 SharedFailoverCandidatesTests and all 16 pre-existing RouteTests pass at 09e7cb25 (20/20). Pure addition confirmed by diff: route.py +53/-0; test_route.py adds the class and widens the datetime import only; no existing caller touched (grep: function referenced nowhere else in tools/). Evidence: .agentsflower/tasks/.runtime/T-360.evidence/T-360.test_route_verbose.txt .agentsflower/tasks/.runtime/T-360.evidence/T-360.commit_diff.patch
New defects (outside the task):
- none in the artifact. Note for the Orchestrator only: T-354's Result attributes the watchdog-failure tracking to "T-350 watchdog-kill-diagnosis" while this Task File's known-context note says T-351 - a task-ID reference discrepancy, not a code issue.
Cannot verify, needs:
- nothing unverified. Context note: the optional full-suite run (not among this task's Checks) reproduced the documented PRE-EXISTING intermittent failure `test_worker_watchdog...test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease` ("managed descendant survived the watchdog") - 731 tests, 1 failed, 6 skipped. T-354 touches only route.py/test_route.py, so the failure cannot be caused by this change; reported as pre-existing, not a pass. Evidence: .agentsflower/tasks/.runtime/T-360.evidence/T-360.full_suite_tail.txt
Proposed memory updates:
- none
