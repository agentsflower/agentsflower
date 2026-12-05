# T-445: Review real context handover (review tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-257
Independent check: none
Branch: t-445-review-t257
Worktree: E:/Projects/AgentFlow/worktrees/t-445-review-t257
Resume: none
Verifies: T-257 @ 1cfed77097684ec44a3bf6fa31a7ffa185a26ff6

## Goal

Independently review T-257 artifact 1cfed77097684ec44a3bf6fa31a7ffa185a26ff6: is_candidate_switch is the
single switch predicate used consistently by failover_notice,
transfer_session_context and run_task handover_note; no-switch paths emit nothing;
the notice carries real saved context verbatim; the canned migration claim is
removed; and the new tests discriminate (would fail pre-change). Read the diff
and code yourself.

## Read first

- `.agentsflower/tasks/T-257-real-context-handover.md` (contract under test, Result at 1cfed77097684ec44a3bf6fa31a7ffa185a26ff6)
- `.agentsflower/tools/failover.py` (is_candidate_switch, failover_notice, transfer_session_context)
- `.agentsflower/tools/run_task.py` (handover_note, launch handover assembly)

## Allowed files

- `.agentsflower/tasks/.runtime/T-445.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_failover.py"` (in a checkout of 1cfed77097684ec44a3bf6fa31a7ffa185a26ff6)
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` (in a checkout of 1cfed77097684ec44a3bf6fa31a7ffa185a26ff6)

## Acceptance criteria

- R-01: [review] is_candidate_switch correctly defines a real supported transition (recorded executor differs, both sides present) and is applied at every message site - no leftover canned notice
- R-02: [review] the handover notice carries actual saved context (previous attempt state) verifiable in content; recovery handover semantics otherwise unchanged
- R-03: [review] no-switch paths (same candidate, missing executor either side, first launch) produce no switch claim anywhere
- R-04: [review] new tests are discriminating on switch vs no-switch; only the four Allowed files changed; suites clean at 1cfed77097684ec44a3bf6fa31a7ffa185a26ff6

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_failover.py"` -> pass (18 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` -> pass (90 passed / 0 failed)
Criteria:
- R-01: pass -   - failover.py:224 `is_candidate_switch` is `bool(a and b) and a != b` on the recorded `tool` (differs + both present); it is the single predicate at every worker-facing site: failover_notice returns "" without it, transfer_session_context returns the history unchanged, and run_task.handover_note adds the "switched to a different candidate" clause only under it (`to=a`, run_task.py:2104). tick.py use_backup touches only unstarted tasks and emits no worker message. No canned notice remains in .agentsflower/tools/ ("seamlessly migrated"/"Full conversation and task contract preserved": zero hits). - evidence: .agentsflower/tasks/.runtime/T-445.evidence/T-445.message-sites.txt
- R-02: pass -    - failover_notice appends `saved` verbatim and the test asserts that exact string in content; the launch-path handover still renders the real captured recovery (stop reason, per-repo `N modified + M untracked`, branch, HEAD, truncation, hasResult) into the attempt record and the worker prompt log; fresh/stopReason gating is unchanged - the switch sentence is the only inserted element. - evidence: .agentsflower/tasks/.runtime/T-445.evidence/T-445.message-sites.txt .agentsflower/tasks/.runtime/T-445.evidence/T-445.checks-run-task.txt
- R-03: pass -    - same `tool` or a missing `tool` on either side makes the predicate False (empty notice, unchanged history, no claim); a first launch has prev=None so no handover is produced at all; the same-candidate retry test asserts `assertNotIn("different candidate", a["handover"])`; devin->manual counts as a real switch per the documented intent (the human's own session). - evidence: .agentsflower/tasks/.runtime/T-445.evidence/T-445.message-sites.txt .agentsflower/tasks/.runtime/T-445.evidence/T-445.discrimination.txt
- R-04: pass - `git show --stat` = exactly the four Allowed files; the new tests fail pre-change (parent failover.py lacks both functions, appends the canned notice even on a same-tool call, TypeErrors on `saved`, and contains the forbidden canned wording; parent handover_note cannot emit "devin -> codex"); suites clean at 1cfed77 (18 of 18 and 90 of 90) - evidence: .agentsflower/tasks/.runtime/T-445.evidence/T-445.checks-failover.txt .agentsflower/tasks/.runtime/T-445.evidence/T-445.checks-run-task.txt .agentsflower/tasks/.runtime/T-445.evidence/T-445.discrimination.txt
New defects (outside the task):
- none in the artifact; cosmetic note only - the Task File header names Worktree `t-445-review-t257`, while the launcher placed this review checkout at `t-257-real-context-handover.t-445` (the same `.t-NNN` suffix pattern as the `.t-444` review worktree); the checked-out commit is the correct 1cfed77 detached HEAD and the worktree stayed clean.
Cannot verify, needs:
- none
Proposed memory updates:
- none
