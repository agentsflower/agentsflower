# T-T-397: Verify estimates vs measured split (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-268 @ 801c2c34f4358eddb1143d78c35845060295b8a5
Independent check: none - independent verifier

## Goal

Independently verify T-268's artifact at the exact SHA
`801c2c34f4358eddb1143d78c35845060295b8a5` in a fresh detached
checkout and session. T-268 stopped byte-size log estimates
from being folded into measured out_tokens/actual_tokens,
made execution_time_seconds and summary/stage model_calls
emit None when no duration/telemetry was recorded (task,
stage, by-model/platform, summary, dashboard usage_metrics),
and fixed stage tasks_with_telemetry counting.

Procedure, fixed: (1) read the diff and Result - studio.py,
dashboard/build.py, test_studio.py, test_dashboard.py only;
(2) run test_studio.py and test_dashboard.py - green incl.
the four new T-268 regressions; (3) independently drive the
extractor: feed a real attempts JSON containing (a) a task
with only a log-file byte size (no token fields), (b) a task
with an explicit Jev token record, (c) a task with no
duration - assert (a) lands in estimated_tokens and never in
actual/out tokens, (b) lands in actual, (c) emits null time
not 0.0 at every aggregate level; (4) drive build.py
usage_metrics on the same fixture - executionSeconds null
when nothing recorded, exact when recorded; (5) confirm
tasks_with_telemetry counts only telemetry-bearing tasks.
## Acceptance criteria

- [ ] V-01: Byte-size-only records reach estimated_tokens
  and never actual/out token fields - independently driven.
- [ ] V-02: Unrecorded duration and zero telemetry emit null
  (not 0/0.0) at task, stage, by-model, summary, and
  dashboard usage_metrics levels.
- [ ] V-03: Recorded durations/tokens/costs unchanged
  (existing suite values still asserted).
- [ ] V-04: The four new tests cover estimate, measure, and
  missing-telemetry cases with nonzero assertions;
  tasks_with_telemetry counts correctly.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (139 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"` -> pass (56 passed / 0 failed)
- `git diff --check` -> pass (clean output)
Criteria:
- V-01: pass - independent fixture (attempts JSON plus 800-byte run.log, no token fields) drives the extractor to emit estimated_tokens 200, explicit_tokens False, actual input/out/tokens all None; same holds in the get_analytics_costs task row. evidence: .agentsflower/tasks/.runtime/T-397.evidence/T-397.verify_t397.py, .agentsflower/tasks/.runtime/T-397.evidence/T-397.verify_output.txt
- V-02: pass - independent fixtures (log-estimate-only, recorded, zero-telemetry) show unrecorded duration and zero telemetry emit null at task, stage, by-model, summary and dashboard usage_metrics levels - never 0 or 0.0; recorded-only aggregates stay exact (180.0s sums only the two recorded durations). evidence: .agentsflower/tasks/.runtime/T-397.evidence/T-397.verify_output.txt
- V-03: pass - recorded values unchanged: fixture asserts exact pass-through (120.0s/60.0s, Jev 100+50=150 tokens, 10+5=15 tokens, 0.001 USD); existing suite green including pre-T-268 assertions (e.g. dashboard 900.0s executionSeconds, T-501/502/503 plan-vs-fact costs)
- V-04: pass - the diff adds exactly 4 tests (test_studio.py: test_log_size_estimate_never_counts_as_measured_tokens, test_analytics_costs_unrecorded_time_and_calls_emit_null; test_dashboard.py: test_unrecorded_duration_is_null_not_zero, test_partial_duration_records_sum_only_what_was_recorded) covering estimate/measure/missing with nonzero assertions, all green; stage/summary/dashboard tasks_with_telemetry counts only telemetry-bearing tasks (4 of 5 in fixture A; 0 in zero-telemetry fixture C)
Notes:
- Verified at detached HEAD 801c2c34f4358eddb1143d78c35845060295b8a5 in the tester worktree; worktree left clean (git status empty after all checks)
- Independent drive used a self-built fixture: 5 ledger+plan tasks (log-size estimate only, Jev route usage, no-duration attempt, fully recorded attempt, plan-only) plus a no-duration-anywhere project and a zero-telemetry project; 66/66 assertions passed
New defects (outside the task):
- pre-existing (identical in HEAD~1, studio.py ~2228-2231): get_analytics_costs raises TypeError `int * NoneType` when a task has explicit tokens and its model resolves to unknown pricing (PRICE_UNKNOWN input/output_per_1m are None) - reproduced in fixture with a non-catalog model name; T-268 did not introduce it
- already reported by T-268 (not re-verified): studio.js `|| 0` fallbacks render null API values as 0 in the Studio cost UI
Cannot verify, needs:
- none
Proposed memory updates:
- none
