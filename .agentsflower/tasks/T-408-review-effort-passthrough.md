# T-408: Review effort passthrough (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-236 @ 3e91b5a522f83735a13293315d0ba2951ad47461
Independent check: none - independent reviewer

## Goal

Review-only verification of T-236's artifact at the exact
SHA `3e91b5a522f83735a13293315d0ba2951ad47461` in a fresh
detached checkout and session. Do not modify anything.

Read `git show 3e91b5a522f83735a13293315d0ba2951ad47461`
(a bounded diff: studio.py Model-line emission +
test_gate.py EffortPassthroughTests) and check each item:

- Correctness: confirm the written Model line now carries
  `effort=` on the same line as the model name, matching
  the `parse_model` contract documented in the task
  template (`Model: <model>[, effort=<level>]`); confirm
  no other writer drops effort.
- Display line: confirm the separate `Effort:` header
  line is still written (get_task_context reads it) or, if
  removed, nothing consumes it.
- Boundary: confirm the new tests exercise the real argv
  run_task builds at launch (tool_argv), not a paraphrase.
- Scope: git show --stat names only the two allowed files
  (studio.py, test_gate.py).
- Honesty: spot-check the Result claims - the argv shapes
  for claude and devin, and the Found-not-fixed disclosure
  about /api/task/create dropping an effort body field -
  against the code.

## Acceptance criteria

- [ ] R-01: Model line emission matches the parse_model
  contract and is the earliest loss point fixed.
- [ ] R-02: Effort display handling stays consistent
  (kept line still written, or removal is provably dead).
- [ ] R-03: Tests reach the real launch argv boundary.
- [ ] R-04: Diff scope is exactly the two allowed files.
- [ ] R-05: No Result claim contradicts the code; the
  /api/task/create disclosure is accurate.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (also `git diff --check HEAD^ HEAD`: clean, no whitespace errors) - evidence: .agentsflower/tasks/.runtime/T-408.evidence/T-408.git-show.txt
Criteria:
- R-01: pass - studio.py:1187 emits `Model: {model}, effort={effort}`; gate.py:214-221 parse_model takes the non-`=` part as model and the `effort=` part as effort, so the emitted line round-trips per the `Model: <model>[, effort=<level>]` contract. gate.parse (gate.py:268) reads only the `Model` header field, so before this change a pool task's effort died at file generation - register_task_pool is the earliest loss point and the fix lands there - evidence: .agentsflower/tasks/.runtime/T-408.evidence/T-408.git-show.txt
- R-02: pass - `Effort: {effort}` is still written (studio.py:1188) and is still consumed: get_task_context reads `Effort:` lines at studio.py:1732-1733 to enrich the task view. The kept line is live, not dead. (Developer's "never parsed" phrasing holds only for the gate/launch path; the display reader keeps it.) - evidence: .agentsflower/tasks/.runtime/T-408.evidence/T-408.git-show.txt
- R-03: pass - the tests call run_task.tool_argv directly with the same signature and argument order as the launch site (run_task.py:1902 `tool_argv(tool, t["role"], prompt, t["model"], t["effort"])`), role "developer" matching the registered task, AGENTFLOW_*_ARGS cleared via patch.dict so env cannot mask the result. All 4 tests pass (0.85s): register->parse->argv for claude, devin tier in --model, no-Model default, malformed refusals - evidence: .agentsflower/tasks/.runtime/T-408.evidence/T-408.effort-tests.txt
- R-04: pass - `git show --stat 3e91b5a` names exactly .agentsflower/tools/studio.py and .agentsflower/tests/test_gate.py - evidence: .agentsflower/tasks/.runtime/T-408.evidence/T-408.git-show.txt
- R-05: pass - argv shapes match the code: claude gets `--model claude-opus-5.5 --effort max` via model_args (run_task.py:385-399); devin gets `--model swe-2-max` with no `--effort` flag plus a stderr warning (run_task.py:395-397). The disclosure is accurate: the /api/task/create handler (studio.py:4423-4536) reads id/title/role/stage/tool/model/goal/allowed/criteria - never `effort` - and writes a bare `Model: {model}` with no `Effort:` line, so a caller-declared effort is silently dropped there. The third Model-line writer, route.py set_header (route.py:470), already appends `effort=` when set, so no other pool-path writer drops it. Developer's "851 passed / 0 failed / 6 skipped" claim is not contradicted: my verbatim rerun ran 851 tests with 1 error, test_dispatch_grant_becomes_worker_lease (PermissionError on a temp .runtime file in the untouched test_launcher_lifecycle.py) - the documented Windows temp-fixture flake class in known-issues.md; it passes in isolated rerun - evidence: .agentsflower/tasks/.runtime/T-408.evidence/T-408.suite-run.txt
New defects (outside the task):
- none
Cannot verify, needs:
- nothing - the full criterion set was checkable in the detached checkout
Proposed memory updates:
- none
