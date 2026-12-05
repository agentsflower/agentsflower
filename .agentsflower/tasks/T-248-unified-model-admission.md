# T-248: Unified model admission policy (F07c)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-247
Independent check: tester
Branch: t-248-unified-model-admission
Worktree: E:/Projects/AgentFlow/worktrees/t-248-unified-model-admission
Resume: none

## Goal

Launch (run_task.py), Jev routing (route.py) and Studio chat (studio.py) must enforce ONE model admission policy: project flags and the supported-backend set are honored identically at every entry, including the Jev backup path - no entry admits a model another refuses.

## Read first

- `.agentsflower/tools/route.py` (admission decision)
- `.agentsflower/tools/run_task.py` (launch admission)
- `.agentsflower/tools/studio.py` (chat model selection)
- `.agentsflower/tests/test_route.py`, `test_run_task.py`, `test_studio.py`

## Allowed files

- `.agentsflower/tools/route.py`
- `.agentsflower/tools/run_task.py`
- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_route.py`
- `.agentsflower/tests/test_run_task.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] U-01: One shared admission check used by launch, routing selection and backup, and chat.
- [ ] U-02: A model refused at launch is equally refused in chat/routing (and vice versa) under the
  same project flags.
- [ ] U-03: Backup selection honors the same policy; allowed models keep working.
- [ ] U-04: Regression coverage executes nonzero cross-entry parity cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: 2c8904f on t-248-unified-model-admission
Files:
- .agentsflower/tools/route.py - new single check project_model_admission(state, tool, model) plus project_state() loader, executable_backend() supported-backend set (managed CLIs/local runtimes + reachable providers) and cli_default_model() resolving the catalogue-declared CLI default; eligibility()/route() filter options and resolved identities by it before Jev and before selection/backup pick; admission() enforces it on the resolved launch identity including --manual headers and now binds an empty Model line's resolved CLI default; backup_ok() enforces it for the Jev backup; module/eligibility/shared_failover_candidates docstrings mark state-less recommend-only paths advisory (outside the policy by contract)
- .agentsflower/tools/run_task.py - docstring: the launch gate documents the shared policy (the gate itself lives in route.admission)
- .agentsflower/tools/studio.py - project_model_allowed and _executable_backend delegate to the shared check; enforce_project_model_whitelist reuses its refusal reason; execute_chat_query gates via route.project_model_admission and rechecks the resolved identity after the gate: the ollama auto-pick/fallback model_id before chat_completion, and the catalogue-resolved CLI default when --model would be omitted
- .agentsflower/tests/test_route.py - ProjectAdmissionTests (shared check, eligibility, backup_ok, launch admission incl. test_admission_binds_the_resolved_cli_default_model for managed and --manual empty-Model launches) and RouteTests flag tests (deactivated platform excluded before Jev, deactivated resolved model rotating choice and removing the backup)
- .agentsflower/tests/test_run_task.py - launch refuses deactivated model/platform before CLI/lease/spawn, backup_ok gives the identical verdict under the same flags, activated model launches normally, test_project_flags_bind_the_resolved_cli_default refuses a deactivated resolved CLI default before spawn
- .agentsflower/tests/test_studio.py - test_chat_and_shared_admission_enforce_one_policy: chat verdicts equal route.project_model_admission verdicts under identical flags including catalogue-only/unknown backends; test_chat_rechecks_the_resolved_model_after_the_gate: the post-gate ollama pick and the resolved CLI default are refused 403 before the backend runs
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (892 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- U-01: pass - route.project_model_admission is the one check: eligibility()/route() (selection + backup identity), admission() (launch incl. --manual and empty-Model resolved defaults via cli_default_model), backup_ok() (Jev backup) and execute_chat_query/project_model_allowed plus the post-gate resolved-model rechecks (chat) all call it with the same state shape
- U-02: pass - test_project_flags_refuse_and_admit_launch_identically shows launch and backup_ok refuse the same (tool, model) under the same flags; test_chat_and_shared_admission_enforce_one_policy asserts identical verdicts for six (tool, model) pairs across chat and the shared check; test_admission_binds_the_resolved_cli_default_model shows managed and --manual launches refuse the same deactivated resolved default
- U-03: pass - backup_ok applies the shared check before quota-hold evaluation and tick.use_backup inherits it (tick.py untouched); RouteTests.test_deactivated_resolved_model_rotates_selection_and_backup shows a deactivated model can neither be selected nor serve as the backup, while flag-clean picks proceed; test_backup_ok_honors_project_flags, test_project_activated_model_launch_proceeds and the flag-clean half of test_project_flags_bind_the_resolved_cli_default confirm allowed models keep working
- U-04: pass - 12 new/extended tests execute cross-entry parity cases in all three test files (launch vs backup vs chat under identical flags, deactivated platform/model, unsupported backend, activated model, resolved CLI default, post-gate ollama pick)
Found, not fixed:
- A model the catalogue cannot name stays outside the model-flag vocabulary by construction: a CLI whose tool-named option declares no 'model' (production model-options.json names none for devin/codex/claude; agy's is null) or an ad-hoc CLI default can only be platform-checked - the flags store deactivates models by id
- plan_route.recommend (plan_route.py:391, outside Allowed files) calls eligibility() without state - advisory planning recommendation, now documented as outside the policy in eligibility()/module docstrings; an executable launch of its pick is still refused by admission()/backup_ok()
- tick.decide (tick.py:482, outside Allowed files) probes assessment_problems only, so a deactivated-tool task is offered 'launch' each round and refused - refusal noise, not a bypass; left as-is per the attempt-2 scope
- state/project-models.json is ambient local state: tests that exercise project_state-dependent code must pass/pin the state explicitly, or a real deactivated platform on the host can leak into verdicts
Proposed memory updates:
- route.py now owns the model admission vocabulary: project_model_admission + project_state + executable_backend + cli_default_model are the shared entry-point policy; any new model entry should call them rather than re-reading project-models.json, and the check must bind the resolved identity (post-gate picks, CLI defaults), not only the requested one
Attempt-2 requirements (from T-422 review R-02 residual paths):
- Post-gate model resolution must re-run the admission check on the RESOLVED
  identity: execute_chat_query resolves the concrete model after the gate
  (ollama select_best_coding_model pick ~studio.py:3978-3990; empty raw_model on
  CLI tools omits --model so the CLI default runs unchecked ~studio.py:3791-3813);
  launch has the symmetric empty-model gap (route.py:1058 platform-only check).
  Either recheck the resolved model or refuse empty-model launches on
  model-required paths - a model the check never saw must not execute.
- shared_failover_candidates (route.py:300-350) and plan_route.recommend
  (eligibility() without state, plan_route.py:391) still ignore project flags.
  If test_failover.py/plan_route changes stay outside Allowed files, document
  them as advisory-only in code comments and keep them in the disclosures.
- tick.decide offering "launch" for deactivated-tool tasks is noise, not a
  bypass - document or leave, do not expand scope.
