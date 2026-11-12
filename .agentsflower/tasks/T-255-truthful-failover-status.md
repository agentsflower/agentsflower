# T-255: Truthful failover reserve status (F11a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-255-truthful-failover-status
Worktree: E:/Projects/AgentFlow/worktrees/t-255-truthful-failover-status
Resume: 141fc5d84b9f7db0ab0e198dbb31d4e9091460ac

## Goal

`get_failover_status()` in `failover.py` marks every non-local tier
`online: True` unconditionally - cloud candidates are declared online
without any check, so quota-exhausted, held, or unreachable providers
report as healthy reserves. Make the status honest: a cloud tier's
`online` must reflect an actual check or be reported as
`unknown`/`unchecked` - never asserted True without evidence. Unknown,
missing, and held/limited states must be distinguishable in the output
(distinct fields or states, not a single optimistic boolean). Keep the
local-runtime probing (`local_adapter.probe_all_runtimes`) as the real
signal for the local tier, bounded by its existing timeout.

## Read first

- `.agentsflower/tools/failover.py` (`get_failover_status` near line 66,
  FAILOVER_TIERS, `resolve_failover_candidate`)
- `.agentsflower/tools/local_adapter.py` (`probe_all_runtimes`,
  `select_best_coding_model`) - reference for how real probing is done
- `.agentsflower/tests/test_local_adapter.py` for probe fixtures

## Allowed files

- `.agentsflower/tools/failover.py`
- `.agentsflower/tests/test_local_adapter.py` (or a new focused
  `test_failover.py` in `.agentsflower/tests/` if none exists - check)
- `.agentsflower/tests/test_failover.py`

## Do not touch

- `route.py`, `tick.py` (T-256), `local_adapter.py` internals,
  `run_task.py`, other tools, state files, remotes, pushes, deployment.
- Do not add network probes that block unbounded - keep bounded timeouts.

## Acceptance criteria

- [ ] S-01: `get_failover_status` never returns `online: True` for a cloud
  tier without an actual check or an explicit basis; unchecked candidates
  report `unknown`/`unchecked` (or equivalent distinct state).
- [ ] S-02: Unknown, missing, and held/limited reserve states are
  distinguishable in the status output (per-candidate or per-tier).
- [ ] S-03: The local tier still reflects the real probe result (online
  iff a local runtime responds); the status command output stays
  consumable by `main()`'s status printer.
- [ ] S-04: Regression coverage executes nonzero cases: asserted-true
  requires evidence, unknown/missing/held distinguishable, local probe
  still drives the local tier.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_local_adapter.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: 141fc5d on t-255-truthful-failover-status
Files:
- .agentsflower/tools/failover.py - get_failover_status now reports evidence per
  cloud candidate (state held|missing|unknown plus a detail string): held when an
  observed hold on the candidate's quota group is in force
  (machine_capacity.limit_until, the same signal route.py uses at admission),
  missing when the mapped option is outside its from/until window or the tool has
  no executable (_cli_present mirrors route.cli_usable), unknown otherwise.
  Cloud tier online is now "unknown" while any candidate is unprobed, False when
  every candidate is held/missing - never True without a check; a basis field
  records the explicit basis. The local tier keeps the real probe
  (probe_all_runtimes at the existing 0.6s timeout, reused for
  select_best_coding_model instead of a second probe) and carries runtimes
  evidence; the status printer appends "[state] - detail" per candidate.
- .agentsflower/tests/test_failover.py - new focused suite (6 tests): asserted-true
  ban, held via a real record_limit in an isolated registry, missing via option
  window and absent executable, local tier driven by the probe on and off, main()
  status output consumable.
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_local_adapter.py"` -> pass (9 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> fail (704 passed / 2 failed of 706, 6 skipped; both failures pre-existing and unrelated - see Found, not fixed)
- `git diff --check` -> pass
Criteria:
- S-01: pass - cloud tier online is "unknown" (unprobed) or False (all candidates
  held/missing); True is unreachable without evidence. Verified by
  test_cloud_tiers_never_claim_online_without_check and by live output.
- S-02: pass - per-candidate state held|missing|unknown with detail; printed as
  "[state] - detail". Verified by test_held_reserve_is_distinguished and
  test_missing_states_are_distinguished.
- S-03: pass - tier 3 online iff the 0.6s local probe finds a runtime (single probe
  feeds select_best_coding_model); main() status prints and --json stays
  serializable. Verified by test_local_tier_*, test_main_status_output_stays_consumable.
- S-04: pass - test_failover.py executes all required nonzero cases (6 tests, all pass).
Found, not fixed:
- test_install.InstallTests.test_git_init_dry_run_creates_nothing fails on this host,
  identically on main without this change: C:\Users\Win10Pro is itself a git
  repository, so temp-dir install targets inherit its HEAD and install.py's dry-run
  plan rightly omits "git commit". Environmental/pre-existing, outside Allowed files.
- test_run_task.RoutingAdmissionTests.test_config_keys_are_not_interpreted_for_other_tools
  errored once in the full-suite run (PermissionError reading a temp runtime file
  under machine load); passes in isolation. Flaky, outside Allowed files.
Proposed memory updates:
- known-issues: the full suite is not green on this host -
  test_git_init_dry_run_creates_nothing fails whenever the temp profile sits inside
  a git repository (C:\Users\Win10Pro has .git); fix the test (e.g. set
  GIT_CEILING_DIRECTORIES) or run it outside that tree.
