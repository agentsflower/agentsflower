# T-366: Verify probe/worker profile parity (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-253 @ f98de2647aa4205af7eb55d6ada07dad4d000c99
Independent check: none - independent verifier

## Goal

Independently verify T-253's artifact at the exact SHA
`f98de2647aa4205af7eb55d6ada07dad4d000c99` in a fresh detached
checkout and session. T-253 made `resource_check` in
`.agentsflower/tools/run_task.py` append the worker's own filtered
`AGENTFLOW_<TOOL>_ARGS` slice (`env_args(tool, model, effort)`,
task `Model:` wins) to both probe argvs; the model probe also
carries the resolved model/effort flags; evidence/diagnostics keep
`<env arg>` placeholders and `envArgsHash` - secrets never appear
in evidence or refusal text. It added two parity tests in
`.agentsflower/tests/test_run_task.py`.

Procedure, fixed: (1) read the diff and the Result's claims; (2)
read `resource_check`/probe construction and confirm both probe
argvs embed the same env-args slice the worker argv carries; (3)
run the run_task tests; (4) confirm no-env behavior is unchanged
(eargs empty -> identical argv/evidence); (5) confirm secret
masking - a token-valued env arg appears only in spawned argv,
never in evidence or refusal text (read the masking + the new
asserts); (6) confirm `Model:` in the Task File still overrides
env-sourced identity.

Known-context note: the suite may show the documented Windows
temp-fixture PermissionError flake (known-issues 2026-10-24/25/26);
the watchdog descendant flake is fixed as of T-351 - if
`test_watchdog_enforces...` fails at this SHA report it honestly.

## Acceptance criteria

- [ ] V-01: Both probe argvs carry the identical filtered
  env-args slice as worker argv (task Model wins), model probe
  adds resolved model/effort flags - verified in code and by the
  new parity tests.
- [ ] V-02: Empty env-args -> argv/evidence byte-identical to
  pre-change; pre-existing exact-argv tests pass.
- [ ] V-03: Secrets masked - env tokens only in spawned argv;
  `<env arg>` placeholders + envArgsHash in records; token absent
  from evidence/refusal text.
- [ ] V-04: Two new tests execute nonzero env-arg parity cases;
  all run_task tests pass at this SHA.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` -> pass (82 passed / 0 failed, 0 errors, 0 skipped; no watchdog or temp-fixture flake observed) - evidence: .agentsflower/tasks/.runtime/T-366.evidence/T-366.test-suite.txt
- `git diff --check` -> pass (exit 0, no output) - evidence: .agentsflower/tasks/.runtime/T-366.evidence/T-366.diff-check.txt
Criteria:
- V-01: pass - resource_check computes `eargs = env_args(tool, model, effort)` (the identical call tool_argv makes, task Model winning inside remove_overridden) and appends it to both spawned probe argvs (`probe = probe + eargs` for builtin and operator-override probes alike; `margv += eargs + tail`); the model probe adds the resolved `model_args(tool, chosen, eff)` flags. Confirmed in code (.agentsflower/tools/run_task.py:1403-1462) and functionally: spawned probe argvs and worker argv carry the same eargs slice - evidence: .agentsflower/tasks/.runtime/T-366.evidence/T-366.functional-parity.txt; the two new parity tests pass - evidence: .agentsflower/tasks/.runtime/T-366.evidence/T-366.new-parity-tests.txt
- V-02: pass - empty env args: mask and eargs are empty so `probe + []`, `argv_hash(probe + [])`, probe_desc and `shown` reduce to the pre-change values; only new evidence field is `envArgsHash: null`. Functionally at this SHA the spawned argvs equal PROBE_ARGS / MODEL_PROBE_ARGS + resolved flags verbatim and evidence holds no placeholders; pre-existing exact-argv tests (test_bootstrap_probe_argv_and_denial, test_selected_model_inference_probe_required_denied_and_recorded) stay green in the 82-test run - evidence: .agentsflower/tasks/.runtime/T-366.evidence/T-366.functional-parity.txt, .agentsflower/tasks/.runtime/T-366.evidence/T-366.test-suite.txt
- V-03: pass - env tokens reach only spawned argv: check["probe"]/modelProbe["argv"] keep `<env arg>` placeholders, envArgsHash/probeHash hold hashes; `probe_answer_missing` uses the joined argv only for echo detection and returns a fixed token, run_capture never serializes argv. Verified functionally for builtin and custom-probe paths: secret token, profile name and custom-probe key are absent from json.dumps(check) and from LaunchError refusal text, which shows `<env arg>` placeholders - evidence: .agentsflower/tasks/.runtime/T-366.evidence/T-366.functional-parity.txt
- V-04: pass - test_probes_execute_the_workers_own_env_args (devin, task-Model override, secret masking) and test_probes_execute_env_args_identity_without_a_task_model (claude, env-sourced model/effort identity) both execute nonzero env-arg parity cases and pass; all 82 run_task tests pass at f98de2647aa4205af7eb55d6ada07dad4d000c99 - evidence: .agentsflower/tasks/.runtime/T-366.evidence/T-366.new-parity-tests.txt, .agentsflower/tasks/.runtime/T-366.evidence/T-366.test-suite.txt
New defects (outside the task):
- none
Cannot verify, needs:
- nothing - all checks ran locally in the detached checkout of the Verifies commit (HEAD f98de2647aa4205af7eb55d6ada07dad4d000c99, clean worktree)
Proposed memory updates:
- none - the documented Windows temp-fixture PermissionError flake did not occur; no new known issues observed
