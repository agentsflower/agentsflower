# T-T-398: Review estimates vs measured split (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-268 @ 801c2c34f4358eddb1143d78c35845060295b8a5
Independent check: none - independent reviewer

## Goal

Review-only verification of T-268's artifact at the exact
SHA `801c2c34f4358eddb1143d78c35845060295b8a5` in a fresh
detached checkout and session. Do not modify anything.

Read `git show 801c2c34f4358eddb1143d78c35845060295b8a5` and
judge:

- Separation: the byte-size log estimate path provably writes
  only estimated_tokens; no code path can fold it into
  out_tokens/actual_tokens/fact fields.
- Null semantics: every aggregate named in the Result (task,
  stage, by-model/platform, summary, dashboard
  usage_metrics executionSeconds and per-model/platform
  seconds) emits None on missing data; no silent 0.0 remains
  except where a recorded value genuinely is 0.
- tasks_with_telemetry: the counter increments only for
  telemetry-bearing tasks.
- Compatibility: recorded-value behavior unchanged; the
  pre-existing cost/duration assertions in the suite still
  hold.
- Tests: the four new tests cover estimate, measure, missing
  with nonzero assertions.
- Scope: the four allowed files only.
- Honesty: every Result claim matches the code, incl. the
  studio.js `|| 0` display-fallback disclosure.
## Acceptance criteria

- [ ] R-01: Estimate path cannot reach measured fields.
- [ ] R-02: Null-on-missing at every named aggregate level.
- [ ] R-03: tasks_with_telemetry counts only real telemetry;
  recorded values unchanged.
- [ ] R-04: Tests cover all three cases with nonzero
  assertions; diff scope is the four allowed files.
- [ ] R-05: No Result claim contradicts the code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (clean output on the detached checkout; `git diff --check 801c2c3^ 801c2c3` on the artifact itself also clean). evidence: .agentsflower/tasks/.runtime/T-398.evidence/T-398.checks-and-scope.txt
Criteria:
- R-01: pass - byte-size log estimates reach only `estimated_tokens` (studio.py:2030); `total_tokens` is recomputed as `in_tokens + out_tokens` (studio.py:2033) inside the same block, and `actual_*`/`fact` fields are gated on `explicit_tokens` (studio.py:2042-2044); `estimated_tokens` has exactly one emission site (studio.py:2284) and no other consumer anywhere in .agentsflower. evidence: .agentsflower/tasks/.runtime/T-398.evidence/T-398.estimate-path-and-studiojs.txt
- R-02: pass - None on missing at every named level: extractor `execution_time_seconds` (studio.py:2046), task row `execution_time_seconds`/`duration_seconds`/`model_calls` (studio.py:2291-2293), stage `execution_time_seconds` init None + conditional sum (studio.py:2372, 2388-2389) and stage `model_calls` (studio.py:2484), by-model/platform `execution_seconds` (studio.py:2496), summary `execution_time_seconds`/`model_calls` (studio.py:2539-2540), dashboard `executionSeconds` and per-bucket `seconds` (build.py:1100, 1092); `_usage_seconds`/`_usage_num` return None on missing. Recorded 0.0 still emitted as 0.0 (genuine).
- R-03: pass - `count_with_telemetry` and stage `tasks_with_telemetry` increment only under `if has_telemetry` (studio.py:2205, 2391); dashboard `fact_tasks`/`tasksWithTelemetry` only when attempts were seen (build.py:1085-1086). Recorded values unchanged: full suite green including pre-existing assertions T-501/502/503 costs, 405.0s/6 calls summary, 900.0s dashboard executionSeconds. evidence: .agentsflower/tasks/.runtime/T-398.evidence/T-398.testsuite-result.txt, .agentsflower/tasks/.runtime/T-398.evidence/T-398.tests-present.txt
- R-04: pass - four new tests present at this SHA and green: test_studio.py:3937 (estimate 200/100 est tokens, measured 100/50/150, missing None) and :3970 (null time/calls at task/stage/summary/platform, model_calls 2 recorded), test_dashboard.py:1047 (null seconds, recorded 30 tokens/0.001 USD) and :1060 (600.0s recorded vs None missing). `git diff --name-only 801c2c3^ 801c2c3` = exactly the four Allowed files. evidence: .agentsflower/tasks/.runtime/T-398.evidence/T-398.tests-present.txt, .agentsflower/tasks/.runtime/T-398.evidence/T-398.checks-and-scope.txt
- R-05: pass - every Result claim verified against the code at this SHA: estimate isolation, null seconds at all levels, model_calls null gates, the previously-dead stage `tasks_with_telemetry` increment, build.py None semantics, suite count 836 passed/0 failed/6 skipped reproduced exactly; studio.js `|| 0` disclosure is accurate (31 occurrences incl. studio.js:658 `summary.model_calls || 0`, :749-750 `Number(x.planned_cost_usd) || 0`; the file is outside Allowed files). evidence: .agentsflower/tasks/.runtime/T-398.evidence/T-398.estimate-path-and-studiojs.txt, .agentsflower/tasks/.runtime/T-398.evidence/T-398.testsuite-result.txt
Notes:
- Reviewed at detached HEAD 801c2c34f4358eddb1143d78c35845060295b8a5 in the tester checkout; worktree left clean, nothing modified.
- Intentional semantic refinement, not a defect: the extractor's top-level-duration fallback guard changed `exec_seconds == 0.0` to `is None`, so a genuinely recorded 0.0 attempt duration is no longer overwritten by a top-level duration - consistent with the "recorded 0 stays 0" rule.
- `estimated_tokens` emits integer 0 for a telemetry-bearing task without log files; it is an estimate-labelled field, not a measured aggregate.
New defects (outside the task):
- none found by this review; T-397's already-reported pre-existing TypeError on unknown-model pricing (studio.py ~2228-2231, present in HEAD~1) was not re-verified here.
Cannot verify, needs:
- none
Proposed memory updates:
- none
