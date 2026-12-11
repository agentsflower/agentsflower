# T-470: Review Stage-9 exception closure (review tester)

Role: tester
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-281
Independent check: none
Branch: t-470-review-t281
Worktree: E:/Projects/AgentFlow/worktrees/t-470-review-t281
Resume: none
Verifies: T-281 @ 7d1328add7cbc4a168f00d5eb87f3dbbb5b1e229

## Goal

Independently review T-281 artifact 7d1328add7cbc4a168f00d5eb87f3dbbb5b1e229 by
checklist in a disposable checkout: inspect `git show` and the surrounding launch
flow, verify that only Jev-sourced routing admission evidence can pass the launch
boundary, verify that the refusal is ordered before admission logging, attempt
creation, capacity leasing and worker spawn, assess whether the new regression
coverage is genuinely discriminating, and confirm that the Stage 9 exception is
closed without deleting its audit history. Run the task's Checks in the checkout
and record results.

## Read first

- `.agentsflower/tasks/T-281-stage9-exception-closed.md` (contract under test, Result at 7d1328add7cbc4a168f00d5eb87f3dbbb5b1e229)
- `.agentsflower/tools/run_task.py` (`cmd_launch` admission boundary and launch ordering)
- `.agentsflower/tests/test_run_task.py` (new retired-exception regression coverage)
- `.agentsflower/docs/project-rules.md` (Temporary Stage 9 repair admission closure)
- `.agentsflower/docs/stage9-orchestration-handoff.md` and `.agentsflower/state/decisions.md` (audit history that must remain readable)

## Allowed files

- `.agentsflower/tasks/.runtime/T-470.evidence/` (evidence output only; name files `T-470.*`)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` (in a checkout of 7d1328add7cbc4a168f00d5eb87f3dbbb5b1e229)

## Acceptance criteria

- R-01: [review] the launch boundary refuses every admission evidence `source` other than `jev` before `route.log_admission`, attempt-record creation, capacity claiming, workdir initialization or worker spawn; no alternate code path in `cmd_launch` bypasses that ordering for managed or manual launches
- R-02: [review] the new regression coverage is discriminating: it reproduces the retired archived entry or equivalent patched seam, proves the managed and `--manual` refusal paths, and would fail on the pre-fix parent 7c8363c5cb800b1e7eac1f25282b40140e01f4ac; assertions cover absence of the runtime attempt record and absence of an `admission` event
- R-03: [review] project-rules records the provision as closed and dated while preserving the original text; the archived runtime entry, Stage-9 handoff, decisions records and historical human-exception route events remain readable as audit data rather than being deleted or rewritten
- R-04: [review] only the three Allowed files changed; the diff has no state, Task File, runtime, remote or deployment side effects; `test_run_task.py` is clean at 7d1328add7cbc4a168f00d5eb87f3dbbb5b1e229 modulo explicitly identified ambient flakes

## Result

<!-- Result lines: keep `evidence:` last on a line, only claimed paths after it;
     every claimed path must sit inside `.agentsflower/tasks/.runtime/T-470.evidence/`
     and be named `T-470.*`. Never put bare `N/N` tokens on an `evidence:` line. -->
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` -> pass (final verbatim run: 91 tests passed, 0 failed, exit 0; two earlier full runs each hit one unrelated ambient Windows fixture flake, diagnosed below and green in isolated reruns)
Criteria:
- R-01: pass - At exact SHA 7d1328add7cbc4a168f00d5eb87f3dbbb5b1e229, `cmd_launch` evaluates `route.admission` at `run_task.py:2046` and applies the non-`jev` refusal at 2054-2056 before `route.log_admission` (2057), resource/capacity work (2067-2076), `init_workdir` (2077), attempt append/write (2113-2114), manual handoff (2129), and worker spawn (2146). Managed and manual launches share this single boundary, and no successful alternate path bypasses it; the targeted retired-exception regression passes at the artifact. evidence: .agentsflower/tasks/.runtime/T-470.evidence/T-470.static-review.txt .agentsflower/tasks/.runtime/T-470.evidence/T-470.retired-exception-test.txt
- R-02: pass - The embedded retired entry matches the canonical archived entry byte-for-byte after only the documented `__FLOW__` adaptation. The test drives both the managed archived entry and the equivalent patched `--manual` seam, asserting nonzero refusal, absence of the runtime attempt record, preservation of the `human-exception` audit event, and absence of an `admission` event. It passes at the artifact; overlaid on pre-fix parent 7c8363c5cb800b1e7eac1f25282b40140e01f4ac it fails, with the parent actually starting the managed attempt and recording `admission` with source `human-exception`. evidence: .agentsflower/tasks/.runtime/T-470.evidence/T-470.static-review.txt .agentsflower/tasks/.runtime/T-470.evidence/T-470.retired-exception-test.txt .agentsflower/tasks/.runtime/T-470.evidence/T-470.parent-discrimination.txt
- R-03: pass - `project-rules.md` opens the provision with the dated closure `Closed 2026-12-09 (T-281)` while the original permission text remains below it; the project-rules hunk is insertion-only. The archived runtime entry remains present with its pre-T-281 timestamp, the Stage-9 handoff and decisions records remain readable, and all scanned route JSON files parse: 48 `human-exception` events across 37 route files plus 10 historical `admission` events carrying source `human-exception` remain readable as audit data. evidence: .agentsflower/tasks/.runtime/T-470.evidence/T-470.audit-preservation.txt .agentsflower/tasks/.runtime/T-470.evidence/T-470.diff-scope.txt
- R-04: pass - The verified commit changes only `.agentsflower/docs/project-rules.md`, `.agentsflower/tests/test_run_task.py`, and `.agentsflower/tools/run_task.py`; `git diff --check` is clean, and the diff contains no state, Task File, runtime, remote, or deployment change. The final verbatim `test_run_task.py` run is green at the artifact. The two earlier single-test full-run failures are explicitly identified ambient Windows fixture flakes, unrelated to this diff and green in isolated reruns. evidence: .agentsflower/tasks/.runtime/T-470.evidence/T-470.diff-scope.txt .agentsflower/tasks/.runtime/T-470.evidence/T-470.check-test-run-task-third.txt .agentsflower/tasks/.runtime/T-470.evidence/T-470.check-test-run-task.txt .agentsflower/tasks/.runtime/T-470.evidence/T-470.check-test-run-task-rerun.txt .agentsflower/tasks/.runtime/T-470.evidence/T-470.flake-isolated-rerun.txt .agentsflower/tasks/.runtime/T-470.evidence/T-470.flake-orphan-isolated-rerun.txt .agentsflower/tasks/.runtime/T-470.evidence/T-470.flake-known-issues.txt
New defects (outside the task):
- none
Cannot verify, needs:
- none
Proposed memory updates:
- none
