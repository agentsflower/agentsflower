# T-367: Review probe/worker profile parity (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-253 @ f98de2647aa4205af7eb55d6ada07dad4d000c99
Independent check: none - independent reviewer

## Goal

Review-only verification of T-253's artifact at the exact SHA
`f98de2647aa4205af7eb55d6ada07dad4d000c99` in a fresh detached
checkout and session. Do not modify anything - review the change
for correctness, security and honesty.

Read the diff `git show f98de2647aa4205af7eb55d6ada07dad4d000c99`
and judge mechanically:

- Parity: `resource_check`'s probe argvs vs `tool_argv`'s env-args
  slice - same `env_args(tool, model, effort)` output? Task
  `Model:` precedence preserved? Model probe's resolved
  model/effort flags present?
- Security: trace every path an env-sourced token can leak -
  `check["probe"]`, `modelProbe["argv"]`, refusal/error text,
  envArgsHash (hash, not value). Confirm `<env arg>` placeholders
  replace values in all recorded fields; the spawned argv itself
  may carry the real token (that is the point).
- No-env regression: eargs empty -> identical behavior.
- Tests: the two new cases assert the claimed parity + masking
  (read asserts); nothing vacuous.
- Scope: only run_task.py + test_run_task.py changed.
- Any Result claim overstated vs the code (including its
  disclosed PermissionError flake).

## Acceptance criteria

- [ ] R-01: Probe argv parity verified in code - same env-args
  slice, same override precedence.
- [ ] R-02: No token reaches evidence, diagnostics or refusal
  text; placeholders + hash are the only recorded forms.
- [ ] R-03: Empty-env path unchanged; existing argv tests intact.
- [ ] R-04: New tests assert real behavior; diff scope is the two
  allowed files.
- [ ] R-05: No Result claim contradicts the code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: partial
Checks:
- `git diff --check` -> pass (exit 0 on the clean detached checkout of f98de2647aa4205af7eb55d6ada07dad4d000c99)
- `python -m unittest discover -s .agentsflower/tests` -> pass (740 passed / 0 failed, 6 skipped - independent rerun at the verified SHA; evidence: .agentsflower/tasks/.runtime/T-367.evidence/T-367.unittest.txt)
Criteria:
- R-01: pass - resource_check calls env_args(tool, model, effort) at run_task.py:1403 with the same (tool, t["model"], t["effort"]) passed to resource_check at :1980 and to tool_argv at :1880, so both probes spawn the identical filtered env-args slice the worker argv embeds (account probe: probe+eargs spawned at :1413-1416; model probe: margv+eargs+tail at :1460-1468 with tail = model_args of the resolved chosen/eff); task Model precedence preserved via the shared env_args/remove_overridden path; resolved model/effort flags present on the model probe; when the model came from env the probe re-declares it, matching the worker's effective identity. evidence: .agentsflower/tasks/.runtime/T-367.evidence/T-367.diff.txt
- R-02: pass - every recorded field holds placeholders or a hash: check["probe"]=probe+mask or None, probeHash=argv_hash(probe+eargs), envArgsHash=argv_hash(eargs) or None, modelProbe["argv"]=shown(base+mask+tail); all 4 access-probe refusals use masked probe_desc, all 4 model-probe refusals use masked shown; probe_answer_missing/probe_payload_error return fixed shape names only; split_args errors name the variable, never the value; main() prints only str(LaunchError) at :2124-2130 so the chained TimeoutExpired cmd (raw argv) is never formatted; the token reaches only the spawned argv. Env-sourced model/effort names appear verbatim in tail and check["model"]/check["effort"], but those are non-secret identity metadata recorded pre-change (:1440-1441) and unmasked in the worker's own masked argv convention - not a token leak.
- R-03: pass - with eargs empty the spawned argvs, probe_desc/shown and every refusal message are identical to pre-change (mask=[] is a no-op concatenation); pre-existing exact-argv tests stay green in the independent 740-test rerun; the only delta is an additive envArgsHash=null key in the persisted resourceCheck - metadata, no behavioral change. evidence: .agentsflower/tasks/.runtime/T-367.evidence/T-367.unittest.txt
- R-04: pass - test_probes_execute_the_workers_own_env_args and test_probes_execute_env_args_identity_without_a_task_model assert spawned probe argvs verbatim, worker-argv tail equality, masked check fields, envArgsHash=argv_hash(eargs) and refusal-text masking (secret and "ops" absent, "<env arg>" present) - real behavior, nothing vacuous; git show --name-only lists exactly .agentsflower/tools/run_task.py + .agentsflower/tests/test_run_task.py. evidence: .agentsflower/tasks/.runtime/T-367.evidence/T-367.diff.txt
- R-05: partial - every substantive claim verified: parity wording matches the code, masking/hash claims hold, the two nonzero cases exist, the disclosed PermissionError flake matches known-issues.md 2026-10-24/25/26 entries, and the claimed 740 passed / 0 failed / 6 skipped reproduced exactly. One overstatement: P-02's "probe argv, evidence and messages are byte-identical to before" - the persisted resourceCheck gains an envArgsHash:null key (set unconditionally at run_task.py:1405, persisted via a["resourceCheck"]=check at :2022), so the no-env evidence record is not literally byte-identical; probe argv and messages are. Documentation-level wording nit, no functional or security impact.
New defects (outside the task):
- none
Cannot verify, needs:
- nothing - all criteria judged in code plus a green independent suite rerun
Proposed memory updates:
- none

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (exit 0 on the clean detached checkout of f98de2647aa4205af7eb55d6ada07dad4d000c99)
- `python -m unittest discover -s .agentsflower/tests` -> pass (740 passed / 0 failed, 6 skipped - independent rerun at the verified SHA, 465.978s; evidence: .agentsflower/tasks/.runtime/T-367.evidence/T-367.unittest2.txt)
Criteria:
- R-01: pass - resource_check builds eargs = env_args(tool, model, effort) at run_task.py:1403 and is called at :1980 with the same (tool, t["model"], t["effort"]) that tool_argv receives at :1880, so both probes spawn the identical filtered env-args slice the worker argv embeds (access probe: probe+eargs spawned at :1414-1416; model probe: margv+eargs+tail at :1462-1468, tail = model_args of the resolved chosen/eff). Task-Model precedence preserved via the shared env_args/remove_overridden path; with no task Model the env-sourced identity passes through eargs for worker and probes alike and the model probe re-declares the resolved model/effort flags (selected_model/selected_effort parse AGENTFLOW_<TOOL>_ARGS), matching the worker's effective identity. evidence: .agentsflower/tasks/.runtime/T-367.evidence/T-367.diff2.txt
- R-02: pass - every recorded field holds placeholders or a hash: check["probe"]=probe+mask or None, probeHash=argv_hash(probe+eargs), envArgsHash=argv_hash(eargs) or None, modelProbe["argv"]=shown(base+mask+tail); all 4 access-probe refusals use masked probe_desc and all 4 model-probe refusals use masked shown; probe_answer_missing/probe_payload_error return fixed shape names only (the joined raw argv stays inside the echo check); split_args errors name the variable, never the value; TimeoutExpired is caught at both probes and re-raised as a masked LaunchError, and main() prints only str(e)/type(e).__name__ at :2124-2129 so the chained cmd (raw argv) is never formatted; run_capture stores nothing. Env-sourced model/effort names appear verbatim in tail and check["model"]/check["effort"] - non-secret identity metadata recorded pre-change (:1440-1441), not a token leak. The token reaches only the spawned argv.
- R-03: pass - with eargs empty, mask=[] is a no-op: spawned argvs, probe_desc/shown and every refusal message are identical to pre-change; the only delta is the additive envArgsHash=null key in the persisted resourceCheck (set unconditionally at :1405, persisted via a["resourceCheck"]=check at :2022) - metadata, no behavioral change; pre-existing exact-argv tests stay green in the independent 740-test rerun. evidence: .agentsflower/tasks/.runtime/T-367.evidence/T-367.unittest2.txt
- R-04: pass - test_probes_execute_the_workers_own_env_args and test_probes_execute_env_args_identity_without_a_task_model assert spawned probe argvs verbatim, worker-argv tail equality, masked check fields, envArgsHash=argv_hash(eargs), resolved-identity re-declaration and refusal-text masking (secret and "ops" absent, "<env arg>" present) - real behavior, nothing vacuous; git show --name-only lists exactly .agentsflower/tools/run_task.py + .agentsflower/tests/test_run_task.py. evidence: .agentsflower/tasks/.runtime/T-367.evidence/T-367.diff2.txt
- R-05: pass - every claim in the checked task's result verified against the code: the parity wording matches, the masking/hash claims hold, the two nonzero cases exist, the disclosed PermissionError flake matches known-issues.md 2026-10-24/25 entries, and the claimed 740 passed / 0 failed / 6 skipped reproduced exactly. Attempt 1 of this review judged R-05 partial on P-02's "evidence ... byte-identical" wording; the checked task's result has since been corrected (P-02 now scopes byte-identical to spawned probe argv and refusal/diagnostic messages and discloses the additive envArgsHash:null key, annotated "corrected after T-367 review"), and the corrected wording is accurate.
New defects (outside the task):
- none
Cannot verify, needs:
- nothing - all criteria judged in code plus a green independent suite rerun
Proposed memory updates:
- none
