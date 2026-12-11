# T-466: Public lifecycle evidence join (F24a lifecycle, decomposed from T-283)

Role: developer
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-476, T-266
Independent check: tester
Branch: t-466-e2e-lifecycle-user-path
Worktree: E:/Projects/AgentFlow/worktrees/t-466-e2e-lifecycle-user-path
Resume: none

## Goal

Close the missing lifecycle evidence join without duplicating accepted coverage: reuse the existing disposable lifecycle/gate scenarios for the downstream worker->verify->accept path, and add only the missing public Studio/task-inception -> Task File -> Jev assessment -> launch-admission segment. Every external provider boundary must be labeled honestly. Defects found become precise seed proposals in the Result, not silent patches.

## Read first

- `.agentsflower/tests/test_scenarios.py` (existing disposable launch -> verify -> accept lifecycle proof)
- `.agentsflower/tests/test_done_gate.py` and `.agentsflower/tests/test_accept.py` (Tester/review/gate/acceptance coverage)
- `.agentsflower/tests/test_studio.py` (Studio API helpers and public endpoints)
- `.agentsflower/tests/test_route.py` and `.agentsflower/tests/test_endcheck.py` (routing/fixture boundaries)
- `.agentsflower/tools/studio.py`, `.agentsflower/tools/route.py`, `.agentsflower/tools/run_task.py` (public entries)
- `.agentsflower/docs/stage10-functional-repair-brief.md` (F24a)

## Allowed files

- `.agentsflower/tests/test_e2e_lifecycle.py`

## Do not touch

- Product code, other test files, state files, ledger rows, remotes, pushes, deployment.
- `CHANGELOG.md`, `.agentsflower/VERSION`, `.agentsflower/state/decisions.md` - Stage-10 release bookkeeping is centralized in T-376.

## Port

PORT=8933

## Acceptance criteria

- [ ] L-01: The Result inventories the exact existing tests that already prove the downstream worker launch -> verify -> acceptance path through public entries, and names any remaining gap precisely.
- [ ] L-02: New regression coverage exercises a Studio public API or UI-facing HTTP task-inception path in a disposable fixture and proves the produced Task File exists and is parseable; direct file writes are fixture setup only, never counted as the Studio step.
- [ ] L-03: New regression coverage invokes `route.py` as a public CLI on that contract and verifies the persisted assessment/requirements-hash binding used by launch admission; any simulated TypeSafe boundary is explicitly labeled and never represented as a live-provider result.
- [ ] L-04: New regression coverage joins the produced contract to public preflight/launch-admission behavior, and `.agentsflower/tests/test_e2e_lifecycle.py` executes nonzero discriminating cases that fail if a required public step is bypassed.
- [ ] L-05: Every defect or unproven external boundary is reported separately in the Result with reproduction evidence and a proposed seed; no product code is patched in this task.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_e2e_lifecycle.py` - L-02, L-03, L-04
- `python -m unittest discover -s .agentsflower/tests` - L-01, L-04, L-05
- `git diff --check` - hygiene

## Result
Outcome: completed
Change: c3230e533e09b5fd65f96691975ec8692903b832 on t-466-e2e-lifecycle-user-path
Files:
- .agentsflower/tests/test_e2e_lifecycle.py - added the disposable public lifecycle regression join: Studio HTTP inception -> generated parseable Task File -> public route.py assessment/binding -> public run_task.py launch admission, with TypeSafe and devin explicitly simulated.
Checks:
- `python -m unittest discover -s .agentsflower/tests -p test_e2e_lifecycle.py` -> pass (2 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> pass (967 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass (no whitespace errors)
Criteria:
- L-01: pass - Existing downstream proof is exact: `.agentsflower/tests/test_scenarios.py::ScenarioTests.test_scenario_bug_fix_simulated_worker` already joins a disposable public launch, simulated worker Result, verification/done evidence, and acceptance merge; `test_scenario_contract_change_reverifies_moved_artifact_and_base`, `test_scenario_quota_limit_recovery_simulated`, and `test_scenario_interrupted_merge_resume_simulated` cover the named downstream variants. `.agentsflower/tests/test_done_gate.py` covers verify outcomes, evidence/binding invalidation, integrated checks, exact-SHA tester evidence, and stale pre-merge evidence; `.agentsflower/tests/test_accept.py` covers acceptance ordering/refusal/merge behavior. The precise remaining gap was only the front join: Studio-generated contract -> public route.py CLI -> launch admission. `test_studio.py` stopped at generated-task/direct `assessment_problems` coverage, `test_route.py` started from handwritten fixtures, and `test_run_task.py` handwrote routing records rather than producing them through that joined path.
- L-02: pass - `StudioInceptionTests.test_studio_http_inception_writes_parseable_task_file` drives loopback Studio HTTP `/api/task/synthesize` then `/api/task/pool/register` for an attached disposable project. It proves exactly one Task File is produced, the registration-reported relative path resolves to it, the heuristic assessment stays draft, and public `gate.py task` parses id, criteria, executable Checks, branch/worktree, and requirements hash while the ledger is ready. No direct file write is counted as the Studio inception step evidence: .agentsflower/tests/test_e2e_lifecycle.py
- L-03: pass - `RouteAdmissionJoinTests.test_simulated_typesafe_route_cli_and_public_launch_admission_join_generated_contract` invokes `route.py T-001 --apply` as a subprocess against the Studio-produced contract. The local TypeSafe endpoint and dummy bearer key are explicitly labeled simulated in the module/test documentation; no live-provider result is claimed. The test verifies one authenticated simulated request, then the persisted schemaVersion-1 Jev record: status ok, request id, selected devin/swe-2-high/high, and requirementsHash equal to the public gate hash before and after `--apply` evidence: .agentsflower/tests/test_e2e_lifecycle.py
- L-04: pass - The same public contract is joined to `run_task.py`: a missing assessment refuses before any attempt or route admission event; an adversarial contract edit makes the persisted hash stale and also refuses before any attempt; after restoration, a fake but explicitly labeled devin CLI passes preflight/model probing and the public launch records a Jev-sourced admission whose requirementsHash, selected option/model/effort, zero deviation, and resource check match the persisted assessment. These discriminating cases fail if inception, routing persistence, hash binding, or launch admission is bypassed evidence: .agentsflower/tests/test_e2e_lifecycle.py
- L-05: pass - No product code was patched. Live TypeSafe/Jev behavior and the real devin provider remain unproven external boundaries because this regression deliberately uses local simulations; the simulations and their limits are named in the test. Additional defects/seed proposals are below rather than silently fixed evidence: .agentsflower/tests/test_e2e_lifecycle.py
Found, not fixed:
- POSIX Studio-generated Worktree defect seed: `.agentsflower/tools/studio.py` line 1279 hard-codes `bs = chr(92)` into the generated Worktree path. Reproduction by POSIX path semantics: for project `/home/u/proj`, the generated string is `/home/u\worktrees\proj-t-001-task`; `PurePosixPath(...).parent` is `/home` and the final component is `u\worktrees\proj-t-001-task`, so the worktree escapes the intended sibling `worktrees/` layout and commonly cannot be created under root-owned `/home`. Proposed seed: add a POSIX-path regression for `register_task_pool` and construct the path with `target_root.parent / "worktrees" / f"{target_root.name}-{tid.lower()}-{slug}"` in product code under a separate task.
- Live TypeSafe boundary seed: add an opt-in, skipped-by-default contract test using a real `TYPESAFE_API_KEY` supplied from outside the repository; it should assert the live request id/provenance without committing or printing secrets. T-466 proves only the documented local simulated boundary.
- Live devin provider boundary seed: extend the existing opt-in real-platform smoke into a human-approved, cost-controlled tiny lifecycle probe, or add a separate opt-in launch probe. T-466's fake executable proves launcher admission mechanics only, not real provider behavior.
- During verification, the first full-suite run hit the already documented Windows temp-fixture locking flake in `test_run_task.RunTaskTests.test_positive_env_bounds_land_on_the_recorded_attempt` (`PermissionError` reading temporary `.runtime\T-001.json`); the unchanged suite then passed completely. This matches the 2026-12-09 known-issues flake wall and is not new product evidence.
Proposed memory updates:
- none
