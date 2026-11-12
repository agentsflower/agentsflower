# T-255: Truthful failover reserve status (F11a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-255-truthful-failover-status
Worktree: E:/Projects/AgentFlow/worktrees/t-255-truthful-failover-status
Resume: none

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
