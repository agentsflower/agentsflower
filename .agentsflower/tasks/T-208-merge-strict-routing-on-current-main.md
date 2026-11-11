# T-208: Merge strict-routing chain onto current main

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Backup Tool: devin
Backup Model: swe-2-max, effort=max
Routing exception: Human authorized an auditable worker launch on Devin swe-2-high/max on 2026-11-03; worker admission only.
Stage: 8
Depends on: none
Independent check: tester
Branch: t-208-merge-strict-routing-on-current-main
Worktree: E:/Projects/AgentFlow/worktrees/t-208-merge-strict-routing-on-current-main
Resume: none

## Goal

Carry strict-routing implementation and migrated fixtures from `25f956b` onto
the current main that already contains telemetry/capacity fix `cc9e3f0`.
Preserve both chains and produce a clean commit whose full suite passes in its
own worktree and integrated merge.

## Read first

- `.agentsflower/tasks/T-200-accept-routing-fixture-chain.md`
- `.agentsflower/tools/route.py`
- `.agentsflower/tests/test_approval.py`
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/tools/route.py`
- `.agentsflower/tools/run_task.py`
- `.agentsflower/tools/tick.py`
- `.agentsflower/tools/dispatch.py`
- `.agentsflower/tests/test_route.py`
- `.agentsflower/tests/test_routing_core.py`
- `.agentsflower/tests/test_routing_scheduler.py`
- `.agentsflower/tests/test_run_task.py`
- `.agentsflower/tests/test_scenarios.py`
- `.agentsflower/tests/test_launcher_lifecycle.py`
- `.agentsflower/tests/test_worker_watchdog.py`
- `.agentsflower/tests/test_endcheck.py`
- `.agentsflower/tests/test_approval.py`
- `.agentsflower/tools/route_report.py`
- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_route_report.py`
- `.agentsflower/tests/test_studio.py`
- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/roles/tool-routing.md`
- `GUIDE.md`
- `GUIDE.ru.md`

## Do not touch

- `.agentsflower/state/`
- `.agentsflower/tasks/`
- release metadata, external repositories, push, tags, deployment

## Setup

Start from current main and cherry-pick `25f956b`; resolve only mechanical
non-overlapping integration issues. Do not revert `cc9e3f0`.

## Port

PORT=8931

## Acceptance criteria

- [ ] C-01: Strict-routing chain from 25f956b is present on top of current main.
- [ ] C-02: Full suite passes in the carrier worktree.
- [ ] C-03: Integrated suite passes with both chains.
- [ ] C-04: Worktree is clean and all changed files are in scope.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`
- `git status --short`

## Result
Outcome: completed
Change: 890ed8914ab17bd9174258b97b0fcb2c4b0eb4bc on t-208-merge-strict-routing-on-current-main
Files:
- .agentsflower/tools/route.py - carried T-194 strict Jev admission (5cd5ec2): a 'Routing exception:' header line is a recorded note, never evidence; _evidence_problems refuses missing/stale/non-ok/low-confidence/malformed/provenance-less records; log_admission always writes an 'admission' event with optional routingException metadata
- .agentsflower/tools/run_task.py - carried T-194 launcher refusal text and exception-note logging
- .agentsflower/tools/tick.py - carried T-194 backup_ok call passing the task so staleness binds backups
- .agentsflower/tests/test_endcheck.py, .agentsflower/tests/test_scenarios.py, .agentsflower/tests/test_run_task.py, .agentsflower/tests/test_routing_core.py, .agentsflower/tests/test_routing_scheduler.py - carried T-197 launch-fixture migration to local Jev evidence (52cb30a)
- .agentsflower/tests/test_approval.py - carried T-198 approval-fixture migration (25f956b)
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (649 passed / 0 failed / 4 skipped in 442.408s, exit 0)
- `git diff --check` -> pass (clean, no output)
- `git status --short` -> pass (clean, no output)
Criteria:
- C-01: pass - one commit 890ed89 applies the exact diff of 1d94e7f..25f956b onto cbacf41 (current main with cc9e3f0); `git diff 25f956b HEAD -- <the 9 carried files>` is empty, so the strict-routing implementation and migrated fixtures are present tree-identical on top of current main. evidence: .agentsflower/tools/route.py .agentsflower/tests/test_approval.py
- C-02: pass - full suite green on branch HEAD 890ed89 in this worktree: 649 tests, 0 failures, 4 skipped (recorded above). evidence: .agentsflower/tests/test_run_task.py
- C-03: pass - the same run is the integrated state: HEAD contains both cc9e3f0 (telemetry/capacity isolation, untouched) and the strict-routing chain; no conflicts on cherry-pick, no source edits needed. evidence: .agentsflower/tools/route_report.py .agentsflower/tests/test_studio.py
- C-04: pass - `git status --short` and `git diff --check` both empty; the commit touches exactly the 9 carried files, all inside Allowed files; no task/state/metadata files changed. evidence: .agentsflower/tools/tick.py .agentsflower/tests/test_endcheck.py
Question or reason: -
Found, not fixed:
- none
Proposed memory updates:
- none

