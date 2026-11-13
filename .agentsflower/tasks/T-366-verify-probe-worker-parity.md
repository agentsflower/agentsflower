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
