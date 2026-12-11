# T-469: Verify Stage-9 exception closure (functional tester)

Role: tester
Tool: devin
Model: swe-2-1-high, effort=high
Stage: 10
Depends on: T-281
Independent check: none
Branch: t-469-verify-t281-functional
Worktree: E:/Projects/AgentFlow/worktrees/t-469-verify-t281-functional
Resume: none
Verifies: T-281 @ 7d1328add7cbc4a168f00d5eb87f3dbbb5b1e229

## Goal

Independently verify T-281 artifact 7d1328add7cbc4a168f00d5eb87f3dbbb5b1e229 end
to end: the retired Stage 9 human-exception path cannot start a worker today. In
a disposable checkout of that SHA, build your own driver (do not just re-run the
developer's test methods): reproduce the archived
`.agentsflower/tasks/.runtime/stage9-human-launch.py` flow against a fixture task
inside its retired window, invoke the real launch boundary, and assert that the
refusal happens before an attempt record, machine lease, admission event or
worker process is created. Prove discrimination by running the same driver
against the pre-fix parent 7c8363c5cb800b1e7eac1f25282b40140e01f4ac, where the
minted human-exception evidence reaches `log_admission` (or otherwise passes the
admission boundary). Confirm the closure note and preserved audit records, then
run the task's Checks in the checkout.

## Read first

- `.agentsflower/tasks/T-281-stage9-exception-closed.md` (contract under test, Result at 7d1328add7cbc4a168f00d5eb87f3dbbb5b1e229)
- `.agentsflower/tools/run_task.py` (`cmd_launch`, routing admission before `route.log_admission`)
- `.agentsflower/tests/test_run_task.py` (`test_retired_stage9_exception_entry_cannot_launch` and nearby admission-refusal fixtures)
- `.agentsflower/docs/project-rules.md` (Temporary Stage 9 repair admission closure)

## Allowed files

- `.agentsflower/tasks/.runtime/T-469.evidence/` (evidence output only; name files `T-469.*`)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` (in a checkout of 7d1328add7cbc4a168f00d5eb87f3dbbb5b1e229)

## Acceptance criteria

- V-01: [functional] invoking the reproduced archived Stage-9 entry against a fixture fully inside its retired window exits nonzero at the artifact; the refusal names the `human-exception` source and occurs before any attempt record, machine lease, worker spawn or `admission` route event
- V-02: [functional] discrimination: the identical driver against the pre-fix parent 7c8363c5cb800b1e7eac1f25282b40140e01f4ac passes the admission boundary far enough to write the `admission` event (or reaches an explicitly later unrelated refusal); record both outcomes and why they prove the new boundary is what changed
- V-03: [functional] the project-rules closure is present and dated, while the archived runtime entry, Stage-9 handoff, decisions records and historical route records remain readable; nothing relied on for audit history was deleted
- V-04: [functional] `test_run_task.py` passes at 7d1328add7cbc4a168f00d5eb87f3dbbb5b1e229; record pass/fail counts and identify ambient flakes separately

## Result

<!-- Result lines: keep `evidence:` last on a line, only claimed paths after it;
     every claimed path must sit inside `.agentsflower/tasks/.runtime/T-469.evidence/`
     and be named `T-469.*`. Never put bare `N/N` tokens on an `evidence:` line. -->
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` -> pass (91 ran / 0 failed / 0 errors / 0 skipped)
Criteria:
- V-01: pass - the independent driver copied the archived entry byte-for-byte (sha256 f8589a918f15cebf163424bf0eb80d618e026623e973798908fe36f978292ef0) into a disposable fixture fully inside its retired window (Stage 9, developer, devin, swe-2-max). At the artifact the invocation exited 1 with `admission evidence source 'human-exception' cannot launch a worker - the human-exception path is retired`; post-state showed no T-001 attempt record, no machine registry/lease, no fake-devin invocation at all (therefore no worker-shaped spawn), and route events only [`human-exception`], with no `admission` event - evidence: .agentsflower/tasks/.runtime/T-469.evidence/T-469.stage9-driver.py .agentsflower/tasks/.runtime/T-469.evidence/T-469.artifact.driver.json .agentsflower/tasks/.runtime/T-469.evidence/T-469.artifact.driver.log
- V-02: pass - the identical driver and archived-entry bytes against the pre-fix parent wrote route events [`human-exception`, `admission`], with the admission event itself sourced from `human-exception`, then stopped only at the later unrelated missing model-inference probe refusal; the artifact instead stopped before `log_admission`. This discriminates the new boundary because the exact run_task diff adds the Jev-only source refusal immediately before `log_admission`: the guard is present at the artifact and absent at the parent, while fixture construction and the driver were unchanged - evidence: .agentsflower/tasks/.runtime/T-469.evidence/T-469.parent.driver.json .agentsflower/tasks/.runtime/T-469.evidence/T-469.parent.driver.log .agentsflower/tasks/.runtime/T-469.evidence/T-469.driver-summary.json .agentsflower/tasks/.runtime/T-469.evidence/T-469.boundary-diff.txt
- V-03: pass - the closure note `**Closed 2026-12-09 (T-281).**` is present in project-rules and the exact diff is insertion-only above the preserved provision text. The archived runtime entry remains readable with the same sha256 used by the driver; the Stage-9 handoff and decisions log remain readable; 401 of 401 historical T-*.route.json files parsed as JSON, including 37 records with human-exception events and the expected T-223/T-224/T-225/T-229/T-230 human-exception admissions - evidence: .agentsflower/tasks/.runtime/T-469.evidence/T-469.audit-scan.json .agentsflower/tasks/.runtime/T-469.evidence/T-469.project-rules-diff.txt
- V-04: pass - the required test_run_task.py selection at the artifact exited 0: 91 ran, 0 failed, 0 errors, 0 skipped, 225.037s; no ambient flake was observed, and the manual-start lines in the output are fixture printouts produced by the tests rather than failures - evidence: .agentsflower/tasks/.runtime/T-469.evidence/T-469.test-run-task.txt
New defects (outside the task):
- none
Cannot verify, needs:
- none
Proposed memory updates:
- none
