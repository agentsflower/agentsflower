# T-483: Close lifecycle public-ledger evidence gap

Role: developer
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-483-lifecycle-public-ledger-evidence
Worktree: E:/Projects/AgentFlow/worktrees/t-483-lifecycle-public-ledger-evidence
Resume: c3230e533e09b5fd65f96691975ec8692903b832

## Goal

T-466 was rejected solely on review tester T-480's R-03 partial finding against
artifact `c3230e533e09b5fd65f96691975ec8692903b832`: the Studio inception test
proves ledger readiness only by direct `tasks.md` substring reads, while the
review contract requires readiness evidence through a public gate/preflight/ledger
interface. T-479 found the artifact otherwise functionally sound and T-480's other
review criteria passed.

Move this task's new branch onto the preserved artifact commit
`c3230e533e09b5fd65f96691975ec8692903b832` (reset the launcher-created branch to
that exact commit, clean tree), then make the smallest test-only repair in
`.agentsflower/tests/test_e2e_lifecycle.py`: prove the Studio-produced task's
ledger readiness through a real public interface subprocess, preferably
`ledger.py show T-001` with row-bound cell parsing or an equivalent public
preflight/ledger command. Direct file reads may remain fixture setup or internal
cross-checks only; they must not be the public evidence. Preserve the existing
positive/negative Studio -> route.py -> launch-admission join and all explicit
simulated TypeSafe/devin boundary labeling. Do not patch product code.

## Read first

- `.agentsflower/tasks/T-466-e2e-lifecycle-user-path.md` (original contract and Result)
- `.agentsflower/tasks/T-479-verify-t466-lifecycle.md` (functional pass evidence)
- `.agentsflower/tasks/T-480-review-t466-lifecycle.md` (R-03 partial finding)
- `.agentsflower/tests/test_e2e_lifecycle.py` (preserved artifact test)
- `.agentsflower/tools/ledger.py` and `.agentsflower/tools/gate.py` (public interfaces)

## Allowed files

- `.agentsflower/tests/test_e2e_lifecycle.py`

## Do not touch

- Product code, other test files, state files, ledger rows, remotes, pushes, deployment.
- `CHANGELOG.md`, `.agentsflower/VERSION`, `.agentsflower/state/decisions.md` - Stage-10 release bookkeeping is centralized in T-376.

## Port

PORT=8933

## Acceptance criteria

- [ ] L-01: The Result inventories the exact existing tests that already prove the downstream worker launch -> verify -> acceptance path through public entries, and names any remaining gap precisely.
- [ ] L-02: Regression coverage exercises a Studio public API or UI-facing HTTP task-inception path in a disposable fixture and proves the produced Task File exists and is parseable; direct file writes are fixture setup only, never counted as the Studio step.
- [ ] L-03: The Studio inception evidence proves ledger readiness through a real public interface subprocess with row-bound status parsing (not a bare substring/direct-file check); `gate.py task` parseability evidence remains separate.
- [ ] L-04: Regression coverage invokes `route.py` as a public CLI on that contract and verifies the persisted assessment/requirements-hash binding used by launch admission; any simulated TypeSafe boundary is explicitly labeled and never represented as a live-provider result.
- [ ] L-05: Regression coverage joins the produced contract to public preflight/launch-admission behavior, and `.agentsflower/tests/test_e2e_lifecycle.py` executes nonzero discriminating cases that fail if a required public step is bypassed.
- [ ] L-06: Every defect or unproven external boundary is reported separately in the Result with reproduction evidence and a proposed seed; no product code is patched in this task.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_e2e_lifecycle.py` - L-02, L-03, L-04, L-05
- `python -m unittest discover -s .agentsflower/tests` - L-01, L-05, L-06
- `git diff --check` - hygiene

## Result
Outcome: completed
Change: fb1aa15557cef9696705110422c144aeb50994ac on t-483-lifecycle-public-ledger-evidence
Files:
- .agentsflower/tests/test_e2e_lifecycle.py - replaced the direct tasks.md substring readiness check with a public `ledger.py show T-001` subprocess helper that requires exactly one row, parses its cells into the ledger columns, verifies the row ID, and asserts that row's Status cell is exactly `ready`.
Checks:
- `python -m unittest discover -s .agentsflower/tests -p test_e2e_lifecycle.py` -> pass (2 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> pass (967 tests run / 0 failed, 6 skipped)
- `git diff --check` -> pass (no whitespace errors)
Criteria:
- L-01: pass - Existing downstream public-entry proof is exact: `.agentsflower/tests/test_scenarios.py::ScenarioTests.test_scenario_bug_fix_simulated_worker` launches through `run_task.py`, verifies through `gate.py verify`, accepts through `accept.py`, and checks the bound task/attempt/header/artifact/base record; `test_scenario_contract_change_reverifies_moved_artifact_and_base` proves moved artifact/base re-verification before acceptance; `test_scenario_quota_limit_recovery_simulated` proves refused relaunch, recovery, verify and acceptance; `test_scenario_interrupted_merge_resume_simulated` proves interrupted acceptance resumes without a duplicate merge. In `.agentsflower/tests/test_done_gate.py`, `BindingTests.test_moved_base_invalidates_the_bound_record`, `test_same_base_accepts`, `test_new_attempt_invalidates_the_bound_record`, `test_header_edit_invalidates_the_bound_record`, and `test_moved_artifact_has_no_bound_record` prove verify-binding invalidation; `IntegratedTests.test_accept_checks_the_integrated_result` and `test_accept_records_integrated_progress` prove the integrated acceptance gate; `VerificationConventionTests.test_tester_pass_for_the_exact_sha_satisfies_the_contract`, `test_tester_pass_for_a_pre_merge_sha_is_stale`, and `test_no_done_tester_fails_the_contract` prove exact-SHA tester evidence semantics. In `.agentsflower/tests/test_accept.py`, `test_developer_steps_in_order`, `test_verify_failure_stops_before_merge`, `test_merge_failure_is_aborted_and_ledger_untouched`, `test_already_merged_branch_is_not_merged_again`, `test_integrated_check_failure_stops_before_merge`, and `test_trial_merge_conflict_stops_before_merge` prove acceptance ordering and refusals. The remaining pre-T-466 evidence gap was precisely the front join Studio-generated contract -> public route.py -> launch admission; this branch carries the test-only join for it. The remaining external gap is live TypeSafe/Jev and real devin provider behavior, intentionally simulated here. evidence: .agentsflower/tests/test_e2e_lifecycle.py
- L-02: pass - `StudioInceptionTests.test_studio_http_inception_writes_parseable_task_file` drives loopback public Studio HTTP `/api/task/synthesize` and `/api/task/pool/register` in a disposable attached project, proves exactly one produced Task File and the registration-reported relative path, and uses public `gate.py task` subprocess output to prove parseability of the id, role, branch, worktree, criteria, executable Checks and requirements hash. Direct file writes are disposable fixture setup or the explicitly restored hash-mutation probe only; no direct write is counted as the Studio inception step. evidence: .agentsflower/tests/test_e2e_lifecycle.py
- L-03: pass - `ledger_show_row` invokes `ledger.py show T-001` as a real public-interface subprocess, requires exactly one nonblank row, splits that row into cells, maps the ten ledger columns, verifies the row-bound ID, and asserts the same row's Status cell is exactly `ready`; the removed evidence was a direct tasks.md substring read. `gate.py task` parseability evidence remains separate in the preceding assertions and is not used as ledger-status evidence. evidence: .agentsflower/tests/test_e2e_lifecycle.py
- L-04: pass - `RouteAdmissionJoinTests.test_simulated_typesafe_route_cli_and_public_launch_admission_join_generated_contract` invokes public `route.py T-001 --apply` on the Studio-produced contract, verifies exactly one authenticated request to the explicitly simulated local TypeSafe boundary, and checks the persisted Jev assessment's request id, source, selected devin/swe-2-high/high identity and requirementsHash equality before and after apply. TypeSafe/Jev is labeled simulated in the module, constants, handler and test docstring; no live-provider result is claimed. evidence: .agentsflower/tests/test_e2e_lifecycle.py
- L-05: pass - the produced contract is joined to public `run_task.py` launch admission: a missing assessment refuses before runtime-attempt creation, a hash-mutated contract refuses as stale before runtime-attempt creation, and the restored valid assessment admits the explicitly fake devin worker with matching Jev source, requirementsHash, request id, tool/model/effort/tier, zero deviation and resource probe metadata. The scoped run executed two nonzero discriminating tests; bypassing inception, routing persistence, hash binding or admission would fail them. evidence: .agentsflower/tests/test_e2e_lifecycle.py
- L-06: pass - no product code was patched; the diff changes only `.agentsflower/tests/test_e2e_lifecycle.py`. Every still-unproven external boundary and the previously identified product defect are reported separately below with reproduction evidence and proposed seeds. evidence: .agentsflower/tests/test_e2e_lifecycle.py
Found, not fixed:
- POSIX Studio-generated Worktree defect: `.agentsflower/tools/studio.py` line 1279 still concatenates `bs = chr(92)` into the generated Worktree path. Reproduction evidence from this branch: `python -c` with `PurePosixPath` printed `/home/u\worktrees\proj-t-001-task`, parent `/home`, final component `u\worktrees\proj-t-001-task`; POSIX path semantics therefore escape the intended sibling `worktrees/` layout. Proposed seed: add a POSIX-path regression for `register_task_pool` and construct the path with `target_root.parent / "worktrees" / f"{target_root.name}-{tid.lower()}-{slug}"` in product code under a separate task.
- Live TypeSafe/Jev boundary remains unproven: reproduction evidence is the passing lifecycle test itself, whose route proof uses loopback `SimulatedTypeSafeHandler`, dummy key `simulated-typesafe-key-not-a-secret` and fixed request id `req_simulated_typesafe_boundary`; it never contacts the live service. Proposed seed: add an opt-in, skipped-by-default contract test using a real `TYPESAFE_API_KEY` supplied from outside the repository, asserting live request id/provenance without committing or printing secrets.
- Live devin provider boundary remains unproven: reproduction evidence is the passing lifecycle test itself, whose launch admission uses the explicitly fake `fake-devin` executable and simulated probe responses; it proves launcher admission mechanics only. Proposed seed: add a human-approved, cost-controlled opt-in tiny real-provider launch probe or extend an existing real-platform smoke under a separate task.
Proposed memory updates:
- none
