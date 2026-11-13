# T-253: Probe and worker profile parity (F09b)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-252
Independent check: tester
Branch: t-253-probe-worker-profile-parity
Worktree: E:/Projects/AgentFlow/worktrees/t-253-probe-worker-profile-parity
Resume: none

## Goal

`resource_check`'s probes must exercise the same account/profile, model and effort the worker will actually use - probing a default profile while launching a different one is a false signal. Probe parameters must be derived from the task's effective launch config, and no secret material may be logged.

## Read first

- `.agentsflower/tools/run_task.py` (`resource_check`, launch config derivation)
- `.agentsflower/tests/test_run_task.py`

## Allowed files

- `.agentsflower/tools/run_task.py`
- `.agentsflower/tests/test_run_task.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] P-01: Probe and worker use identical account/profile/model/effort for a non-default
  task config - proven at the probe-construction site.
- [ ] P-02: Default-config tasks keep current probe behavior.
- [ ] P-03: No secret/token material appears in probe logs.
- [ ] P-04: Regression coverage executes nonzero parity cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: f98de26 on t-253-probe-worker-profile-parity
Files:
- .agentsflower/tools/run_task.py - resource_check appends the worker's own filtered env args (env_args(tool, model, effort)) to both probe argvs; evidence and diagnostics keep <env arg> placeholders and envArgsHash
- .agentsflower/tests/test_run_task.py - two nonzero parity cases (task-Model override, env-sourced identity) asserting probe argv against the tool_argv env-args slice and resolved model flags, plus secret masking
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (740 passed / 0 failed, 6 skipped; the first run's lone error was the documented Windows temp-fixture PermissionError flake, green in isolated rerun and on the rerun reported here)
- `git diff --check` -> pass
Criteria:
- P-01: pass - both probes execute the identical AGENTFLOW_<TOOL>_ARGS slice the worker argv embeds (env_args with the task's Model line winning), and the model probe adds the resolved model/effort flags; proven at the probe-construction site by the new parity tests matching spawned probe argv to the tool_argv env-args slice (.agentsflower/tests/test_run_task.py)
- P-02: pass - with no machine args eargs is empty, so spawned probe argv and all refusal/diagnostic messages are byte-identical to before; the persisted resourceCheck record gains one additive metadata key `envArgsHash: null` (set unconditionally, hash of an empty list is not persisted - corrected after T-367 review). Pre-existing exact-argv tests (test_bootstrap_probe_argv_and_denial, test_selected_model_inference_probe_required_denied_and_recorded) stay green
- P-03: pass - env tokens reach only the spawned argv: check["probe"]/modelProbe["argv"] hold <env arg> placeholders, envArgsHash holds a hash; the new test asserts the secret token appears in neither evidence nor refusal text (.agentsflower/tests/test_run_task.py)
- P-04: pass - two new regression cases execute both probes with nonzero env args (task-Model override on devin; env-sourced model/effort identity on claude)
Found, not fixed:
- Windows temp-fixture flake class: under full-suite runs a temp tasks\.runtime\T-001.json read can hit PermissionError; already recorded in .agentsflower/state/known-issues.md (2026-10-24/25/26 entries), passes isolated
Proposed memory updates:
- none - the flake is already in .agentsflower/state/known-issues.md
