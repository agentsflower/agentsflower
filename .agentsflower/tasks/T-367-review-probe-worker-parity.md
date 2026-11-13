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
