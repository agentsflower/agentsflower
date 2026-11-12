# T-302: Review truthful failover status (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Verifies: T-255 @ 141fc5d84b9f7db0ab0e198dbb31d4e9091460ac
Independent check: none - independent reviewer

## Goal

Independent code review of T-255's artifact at the exact SHA
`141fc5d84b9f7db0ab0e198dbb31d4e9091460ac` in a fresh detached checkout.
This is REVIEW, not functional testing: read the diff closely and judge
scope fidelity, regression coverage quality, and hidden behavior.
Report findings; do not modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - every changed file inside the Allowed
  list (failover.py + its test); nothing else changed.
- [ ] R-02: No weakened or deleted tests; new coverage drives the
  unknown/missing/held distinctions for real.
- [ ] R-03: The honesty rule is airtight: read every code path that
  sets `online` (or its replacement) - no branch can emit a confident
  online state without a check or explicit basis.
- [ ] R-04: `resolve_failover_candidate` and the status printer stay
  compatible with the new state shape; no consumer reads a field the
  diff removed.
- [ ] R-05: No hidden behavior: no unrelated edits, no debug leftovers,
  no commented-out logic, no new unbounded probes.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_local_adapter.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_local_adapter.py"` -> pass (9 passed / 0 failed) - evidence: .agentsflower/tasks/.runtime/T-302.evidence/T-302.check1_test_local_adapter.txt
- `git diff --check` -> pass (exit 0, no output; whole branch diff main...HEAD also clean) - evidence: .agentsflower/tasks/.runtime/T-302.evidence/T-302.diff_and_scope.txt
Criteria:
- R-01: pass - detached checkout at 141fc5d, merge-base with main is 787f042; `git diff main...HEAD --stat` shows exactly two files: .agentsflower/tools/failover.py (+65/-3) and the new-file .agentsflower/tests/test_failover.py (+133). The contract's Allowed list names failover.py plus explicitly permits a new focused test_failover.py when none exists (new file mode confirms). Nothing else changed; worktree porcelain clean - evidence: .agentsflower/tasks/.runtime/T-302.evidence/T-302.diff_and_scope.txt
- R-02: pass - no existing test weakened or deleted: test_local_adapter.py is untouched by the diff and passes 9/9; the only test change is additive. The new suite drives the distinctions for real, not tautologies: held via a real machine_capacity.record_limit in an isolated AGENTFLOW_MACHINE_STATE_DIR registry (asserting group-scoping - the devin:devin hold marks mapped swe-2-high held but leaves group-unknown kimi-k3 unknown), missing via both the real codex-gpt-6.1-sol `until` window and an absent executable through mocked shutil.which, unknown via unprobed devin, local tier asserted in both probe directions, main() status output asserted consumable; 6/6 green on the artifact - evidence: .agentsflower/tasks/.runtime/T-302.evidence/T-302.test_failover_suite.txt
- R-03: pass - every `online` write path read: local tier = bool(best_local) from the real probe_all_runtimes(timeout=0.6) (basis "probe"); cloud tiers = False only when ALL candidates are held/missing, else the string "unknown" (basis "no live check performed") - True is unreachable. _cloud_candidate_state mirrors route.cli_usable/live_reason admission evidence: option from-until window -> missing, machine_capacity.limit_until(tool, quota_group) -> held, absent executable -> missing, unreadable hold state -> unknown with detail. Live runs confirm: clean registry gives "Online: unknown" on both cloud tiers with codex "[missing] - unavailable since 2026-10-17"; an isolated devin:devin hold prints "devin:swe-2-high [held] - limited until 2026-11-12T16:53:09Z" while unmapped devin candidates correctly stay [unknown] - evidence: .agentsflower/tasks/.runtime/T-302.evidence/T-302.live_status.txt, .agentsflower/tasks/.runtime/T-302.evidence/T-302.live_status_held.txt
- R-04: pass - resolve_failover_candidate is unmodified and reads the FAILOVER_TIERS module constant, whose shape is untouched (get_failover_status works on dict(t) copies and only replaces the copy's candidates list, never mutating the constant); its no-arg select_best_coding_model() call remains valid (models=None still probes internally). The status printer reads new fields defensively via c.get("state")/c.get("detail") so stateless local-tier candidates print cleanly; `status --json` parsed live. All field changes are additive (basis, runtimes, state, detail); nothing a consumer reads was removed; test_local_adapter.py exercises resolve+transfer and passes - evidence: .agentsflower/tasks/.runtime/T-302.evidence/T-302.live_status.txt
- R-05: pass - every added import is used (glob, shutil, date, machine_capacity, quota_groups); no unrelated edits, no debug leftovers, no commented-out logic; no new probes at all - state comes from local files/PATH only, and the sole network probe remains the bounded 0.6s local runtime probe, now reused once to feed both `online` and select_best_coding_model (the passed model dicts replicate get_available_models' exact runtime_id/base_url/runtime_type shape) - evidence: .agentsflower/tasks/.runtime/T-302.evidence/T-302.diff_and_scope.txt
Observations:
- cloud `online` is now tri-typed: bool False or the string "unknown" (local tier stays bool). Honest and permitted by the contract's "distinct state" wording; no in-repo consumer tests its truthiness (printer prints verbatim, --json serializes). Only relevant if an external consumer ever does `if tier["online"]`.
- supplementary evidence: full suite at this SHA ran 706 tests with 1 failure - test_git_init_dry_run_creates_nothing, the known environmental failure (%TEMP% sits inside the git-owned C:/Users/Win10Pro tree, so install.py's dry-run plan rightly omits "git commit"); unrelated to this diff, identical to T-255's report and T-301's independent reproduction; the test_run_task PermissionError flake did not recur - evidence: .agentsflower/tasks/.runtime/T-302.evidence/T-302.full_suite_summary.txt
New defects (outside the task):
- none
Cannot verify, needs:
- nothing
Proposed memory updates:
- none - the environmental test_install failure is already proposed for known-issues by T-255 and independently confirmed by T-301 and this run
