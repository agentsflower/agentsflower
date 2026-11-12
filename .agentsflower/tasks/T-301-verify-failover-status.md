# T-301: Verify truthful failover status (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Verifies: T-255 @ 141fc5d84b9f7db0ab0e198dbb31d4e9091460ac
Independent check: none - independent verifier

## Goal

Independently verify T-255's artifact at the exact SHA
`141fc5d84b9f7db0ab0e198dbb31d4e9091460ac` in a fresh detached checkout
and session. T-255 made `get_failover_status` honest (F11a): cloud
tiers are no longer declared `online: True` unchecked; unknown,
missing and held states are distinguishable; the local tier still
reflects the real probe.

Procedure, fixed: (1) read `get_failover_status` at this SHA and how
tiers report state; (2) call it (or the failover CLI `status`) in the
checkout -> cloud tiers report unknown/unchecked or an evidence-based
state, NEVER asserted True without a check; (3) simulate/reason the
three states (unknown vs missing vs held) -> distinguishable in the
output; (4) the local tier still mirrors `local_adapter`'s probe;
(5) the `failover.py status` printer consumes the new shape;
(6) mutation: restore unconditional `online: True` -> new tests FAIL;
(7) baseline at the parent commit shows asserted-true cloud tiers;
(8) run the Checks.

## Acceptance criteria

- [ ] V-01: Cloud tier never reports `online: True` without a check
  or explicit basis; unchecked -> unknown/unchecked (or equivalent).
- [ ] V-02: Unknown, missing, and held/limited states are
  distinguishable in the status output.
- [ ] V-03: Local tier still reflects the real `local_adapter` probe;
  `status` command output consumable.
- [ ] V-04: `python -m unittest discover -s .agentsflower/tests -p
  "test_local_adapter.py"` passes.
- [ ] V-05: Mutation check - restoring unconditional True makes the
  new tests FAIL; restore and confirm green.
- [ ] V-06: Pre-fix baseline - at the parent commit cloud tiers report
  online without evidence (the defect); before/after.
- [ ] V-07: `git diff --check` clean; the known environmental
  test_install.py failure is not a defect of this artifact.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_local_adapter.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_local_adapter.py"` -> pass (9 passed / 0 failed) - evidence: .agentsflower/tasks/.runtime/T-301.evidence/T-301.check1_test_local_adapter.txt
- `python -m unittest discover -s .agentsflower/tests` -> fail (699 passed / 1 failed of 706, 6 skipped) - the single failure is test_install.InstallTests.test_git_init_dry_run_creates_nothing, the known environmental failure (see V-07) - evidence: .agentsflower/tasks/.runtime/T-301.evidence/T-301.check2_full_suite.txt
- `git diff --check` -> pass (exit 0, no output)
Criteria:
- V-01: pass - at 141fc5d cloud tiers can only report online "unknown" (any unprobed candidate) or False (all candidates held/missing); no path sets True. Live `failover.py status` shows Tier 1/2 "Online: unknown", and `status --json` yields tiers online = ["unknown","unknown",False] - evidence: .agentsflower/tasks/.runtime/T-301.evidence/T-301.live_status.txt
- V-02: pass - states are distinguishable per candidate with detail text: live run shows codex:gpt-6.1-sol "[missing] - unavailable since 2026-10-17" vs devin/claude "[unknown] - no live check performed"; a devin hold recorded in an isolated registry yields "[held] - limited until 2026-11-12T16:35:35Z" on all three devin candidates, flipping Tier 2 to Online: False while Tier 1 stays "unknown" - evidence: .agentsflower/tasks/.runtime/T-301.evidence/T-301.live_status_held.txt
- V-03: pass - tier 3 online is exactly the real probe result (probe_all_runtimes at 0.6s feeds select_best_coding_model once, basis "probe", runtimes attached); on this host nothing answers -> Online: False, best_model "None online". test_local_tier_reflects_the_probe and test_local_tier_offline_when_nothing_answers cover both directions; `status` printer prints the new shape and returns 0 - evidence: .agentsflower/tasks/.runtime/T-301.evidence/T-301.live_status.txt
- V-04: pass - evidence: .agentsflower/tasks/.runtime/T-301.evidence/T-301.check1_test_local_adapter.txt
- V-05: pass - mutation applied in the disposable checkout (cloud branch restored to `t_copy["online"] = True`): test_failover.py -> FAILED (failures=2): test_cloud_tiers_never_claim_online_without_check and test_held_reserve_is_distinguished. File restored via git checkout, rerun 6/6 OK, worktree clean - evidence: .agentsflower/tasks/.runtime/T-301.evidence/T-301.mutation_run.txt
- V-06: pass - parent 787f042 get_failover_status executed directly: tiers online = [True, True, False] (asserted-true cloud tiers, the defect); fixed SHA reports ["unknown","unknown",False] - evidence: .agentsflower/tasks/.runtime/T-301.evidence/T-301.baseline_parent_online.txt
- V-07: pass - `git diff --check` clean. The only full-suite failure is environmental and pre-existing: %TEMP% sits inside the git repository C:/Users/Win10Pro (git rev-parse --show-toplevel resolves to it), so install.py's dry-run plan rightly omits "git commit"; unrelated to this diff - evidence: .agentsflower/tasks/.runtime/T-301.evidence/T-301.check2_full_suite.txt
New defects (outside the task):
- none
Cannot verify, needs:
- nothing
Proposed memory updates:
- known-issues: T-255's proposal stands and is reproduced here - the full suite is not green on this host solely because test_git_init_dry_run_creates_nothing runs its temp fixture inside the git-owned C:/Users/Win10Pro tree; fix the test (e.g. GIT_CEILING_DIRECTORIES or a fixture outside that tree). The second failure the developer saw (test_run_task PermissionError flake) did not reproduce in this run, consistent with the documented Windows temp-fixture flake class.
