# T-422: Review unified model admission (review tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-248
Independent check: none
Branch: t-422-review-t248
Worktree: E:/Projects/AgentFlow/worktrees/t-422-review-t248
Resume: none
Verifies: T-248 @ 2c8904f6933439bc72b7d1fe7d8dbe4f1cab132d

## Goal

Independently review T-248 artifact 2c8904f6933439bc72b7d1fe7d8dbe4f1cab132d: the shared check is genuinely the single policy at all four entries (launch, routing selection, Jev backup, chat); no entry retains a divergent or weaker check; filtering happens before selection and before the backup pick; test coverage exercises real cross-entry parity. Read the diff and code yourself.

## Read first

- `.agentsflower/tasks/T-248-unified-model-admission.md` (contract under test, Result at 2c8904f6933439bc72b7d1fe7d8dbe4f1cab132d)
- `.agentsflower/tools/route.py` (project_model_admission, eligibility, admission, backup_ok)
- `.agentsflower/tools/studio.py` (execute_chat_query admission)
- `.agentsflower/tools/run_task.py` (launch gate)

## Allowed files

- `.agentsflower/tasks/.runtime/T-422.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_route.py"` (in a checkout of 2c8904f6933439bc72b7d1fe7d8dbe4f1cab132d)

## Acceptance criteria

- R-01: [review] every named entry (route eligibility/selection, route.admission for launch incl. --manual, backup_ok, execute_chat_query/project_model_allowed) delegates to the shared check - enumerate the call sites yourself
- R-02: [review] no residual divergent path admits a model the shared check sees - check for bypasses, duplicated flag logic, order-of-checks gaps, and whether resolved identities (post-gate picks, catalogue-declared CLI defaults) are rechecked. Acceptable disclosed boundary, owned by follow-up T-423: a managed CLI whose catalogue declares no default model resolves '' and runs platform-checked only on empty-Model paths, so a flag-deactivated model equal to that unnamed internal default can still execute; that is a catalogue-data gap, not a bypass of the unified check, and is honestly disclosed in the artifact
- R-03: [review] tests genuinely exercise cross-entry parity under identical flags (same state shape), including deactivated platform/model and unsupported backend
- R-04: [review] no unrelated changes beyond Allowed files; suite clean at 2c8904f6933439bc72b7d1fe7d8dbe4f1cab132d

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_route.py"` -> pass (27 passed / 0 failed)
Criteria:
- R-01: pass - .agentsflower/tasks/.runtime/T-422.evidence/T-422.attempt4.call-sites.txt - independently enumerated in the 2c8904f checkout: route() loads project_state once (:615) and filters options pre-Jev via eligibility(state) (:616 -> :227,:236), then re-filters the resolved identity out of `order` via project_model_admission(state, tool, resolved model) (:663-670) before choice (:678) and before the backup pick (:709-714 over the filtered order); run_task calls route.admission at :2033 before the `if not manual` split (:2043), and admission() binds the resolved identity for managed and header (--manual, tool=None) launches alike, resolving an empty Model line through cli_default_model (:1078-1087); backup_ok applies the shared check before the quota-hold check (:1126 vs :1130, consumer tick.py:594); execute_chat_query gates at studio.py:3965, rechecks the resolved ollama pick (:3994) and the catalogue-resolved CLI default (:4048-4054); project_model_allowed/enforce_project_model_whitelist/_executable_backend delegate (:3343,:3394,:3412 -> route.executable_backend); MANAGED_BACKENDS = {agy,claude,codex,devin,ollama} verified at runtime; studio.py flag reads outside route.py (:2910,:2945,:3369,:3376) are probe/status/fallback annotation paths, :3330 is the flag-store writer - none admits a model, so no duplicated admission logic remains evidence: .agentsflower/tasks/.runtime/T-422.evidence/T-422.attempt4.call-sites.txt
- R-02: pass - .agentsflower/tasks/.runtime/T-422.evidence/T-422.attempt4.call-sites.txt (RESIDUAL section) - no bypass, no duplicated flag logic and no order-of-checks gap found: every execution entry gates the identity the check resolved. The one residual is the criterion's own acceptable disclosed boundary, element for element: a managed CLI whose catalogue declares no default model - cli_default_model() returns '' for ALL FIVE managed backends at runtime (no namesake option for devin/claude/codex/ollama; agy's declares only model_by_effort) - resolves '' and runs platform-checked only on empty-Model paths (route.py:1083-1087; studio.py:4049 `if resolved:`), so a flag-deactivated model equal to that catalogue-unnamed internal default can still execute (repro: deactivate 'swe-2-high' on devin, launch `Tool: devin` with an empty Model line - admitted on the platform clause, the CLI runs its default); a catalogue-data gap, not a bypass of the unified check; honestly disclosed in the artifact (T-248 Found-not-fixed bullet 1); owned by follow-up T-423 (ledger: ready). Two-ways reading, stated per role: attempts 2/3 judged this partial, reading 'unnamed internal default' as 'unnameable by the flag vocabulary'; I read the clause as written - 'unnamed' means not declared in the catalogue while the model remains flag-deactivatable, which the clause itself presupposes ('a flag-deactivated model equal to' it), and T-423's remedy (declare 'model' on the tool-named options so the check binds the resolved default) is exactly the fix for this case, confirming the boundary owns it. If the Orchestrator intended the narrower reading, R-02's wording needs sharpening. Outside the boundary: backup_ok resolves only `model or env_model` (:1126), but every launch it enables re-passes route.admission - refusal noise, not execution; shared_failover_candidates (route.py:316), plan_route.recommend (plan_route.py:391), project_model_fallback (studio.py:3346) and tick.decide (tick.py:482) carry no state and are advisory recommend-only - their picks are re-gated at launch. evidence: .agentsflower/tasks/.runtime/T-422.evidence/T-422.attempt4.call-sites.txt
- R-03: pass - .agentsflower/tasks/.runtime/T-422.evidence/T-422.attempt4.check-test_route.txt plus direct test reads - test_chat_and_shared_admission_enforce_one_policy (test_studio.py:3184) asserts identical verdicts of the shared check and the chat endpoint for six (tool,model) pairs (deactivated platform, deactivated model, unreachable catalogue-only provider, unknown backend, two admitted) under one saved state shape; run_mock.assert_not_called() proves the refused CLI never runs and the admitted path returns 200; test_chat_rechecks_the_resolved_model_after_the_gate (:3231) refuses the post-gate ollama pick and the resolved CLI default before the backend runs; test_project_flags_refuse_and_admit_launch_identically (test_run_task.py:2048) runs real launches refused before attempt record, CLI, lease and spawn under two flag shapes with backup_ok giving identical verdicts; test_project_flags_bind_the_resolved_cli_default (:2099) refuses a deactivated catalogue-resolved default before spawn; test_admission_binds_the_resolved_cli_default_model (test_route.py:573) covers managed and --manual (tool=None) empty-Model launches; RouteTests flag tests show deactivated options never reach Jev and a deactivated resolved model rotates out of selection and out of the backup evidence: .agentsflower/tasks/.runtime/T-422.evidence/T-422.attempt4.check-test_route.txt
- R-04: pass - .agentsflower/tasks/.runtime/T-422.evidence/T-422.attempt4.diff-scope.txt, .agentsflower/tasks/.runtime/T-422.evidence/T-422.attempt4.full-suite.txt - diff 62b3626..2c8904f touches exactly the six Allowed files; git diff --check clean; full suite at this checkout of 2c8904f: 892 tests, 0 failed, 6 skipped (ran in this review session); no ambient project-models state file in the review checkout (project_state() -> {}), so no flag leak into the measurements evidence: .agentsflower/tasks/.runtime/T-422.evidence/T-422.attempt4.diff-scope.txt .agentsflower/tasks/.runtime/T-422.evidence/T-422.attempt4.full-suite.txt
New defects (outside the task):
- none beyond the R-02 residual, which is the criterion's own disclosed boundary owned by T-423
Cannot verify, needs:
- none
Proposed memory updates:
- attempt 4 diverges from attempts 2/3 on R-02 reading, not on facts: the residual matches the criterion's acceptable disclosed boundary verbatim, so this verdict is pass; if the intended meaning was 'internal default unnameable by flags', sharpen R-02 - as written, 'a flag-deactivated model equal to that unnamed internal default' accepts a nameable, flag-deactivated default still executing on empty-Model paths
- recovery note: the handover's 'no Result yet' was stale again - attempt 3's Result and attempt3.* evidence were already in place when this attempt launched; this attempt is a redundant but independent re-review of the same artifact 2c8904f, with its own evidence under attempt4.*
