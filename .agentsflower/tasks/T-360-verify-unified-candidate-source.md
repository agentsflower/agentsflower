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
