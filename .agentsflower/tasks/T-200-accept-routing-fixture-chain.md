# T-200: Carry complete strict-routing fixture chain for acceptance

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Backup Tool: devin
Backup Model: swe-2-max, effort=max
Routing exception: Human authorized an auditable worker launch on Devin swe-2-high/max on 2026-11-03; this does not weaken mandatory Jev enforcement.
Stage: 8
Depends on: none
Independent check: tester
Branch: t-200-accept-routing-fixture-chain
Worktree: E:/Projects/AgentFlow/worktrees/t-200-accept-routing-fixture-chain
Resume: none

## Goal

Carry the already implemented strict-routing chain through commit `25f956b`
with an accurate complete scope so gate can verify it. Do not change product
behavior; preserve enforcement `e011c53`, fixture migration `52cb30a`, and
approval fixture `25f956b` exactly.

## Read first

- `.agentsflower/tasks/T-194-routing-admission-enforcement.md`
- `.agentsflower/tasks/T-197-migrate-routing-fixtures.md`
- `.agentsflower/tasks/T-198-migrate-approval-fixture.md`
- `.agentsflower/tests/test_approval.py`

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

## Do not touch

- `.agentsflower/state/`
- `.agentsflower/tasks/`
- release metadata, external repositories, push, tags, deployment

## Setup

Start from or cherry-pick `25f956b`; make no source changes unless required to
preserve the exact chain. Run the full suite and create one clean carrier
commit only if the branch requires it.

## Port

PORT=8925

## Acceptance criteria

- [ ] C-01: The exact strict-routing implementation and all migrated fixtures from 25f956b are preserved.
- [ ] C-02: Full suite passes with no failures.
- [ ] C-03: Worktree is clean and the carrier commit scope matches the complete chain.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`
- `git status --short`

## Result
Outcome: completed
Change: 25f956befaf9866f4bbcab6bd60de60522e3f552 on t-200-accept-routing-fixture-chain
Files:
- (no edits by this task; `git reset --hard` moved the launcher-created branch tip 1d94e7f onto 25f956b verbatim) `.agentsflower/tools/route.py`, `.agentsflower/tools/run_task.py`, `.agentsflower/tools/tick.py` - carried T-194 strict Jev admission (5cd5ec2, tree-identical cherry-pick of e011c53: `git diff e011c53 5cd5ec2` empty)
- `.agentsflower/tests/test_endcheck.py`, `.agentsflower/tests/test_scenarios.py`, `.agentsflower/tests/test_run_task.py`, `.agentsflower/tests/test_routing_core.py`, `.agentsflower/tests/test_routing_scheduler.py` - carried T-197 fixture migration 52cb30a
- `.agentsflower/tests/test_approval.py` - carried T-198 approval fixture 25f956b
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (642 passed / 0 failed / 4 skipped in 429.928s, exit 0)
- `git diff --check` -> pass (clean, no output)
- `git status --short` -> pass (clean, no output)
Criteria:
- C-01: pass - the branch carries the exact chain 1d94e7f -> 5cd5ec2 (T-194 enforcement, tree-identical to e011c53) -> 52cb30a (T-197 fixtures) -> 25f956b (T-198 approval fixture); `git diff e011c53 HEAD -- .agentsflower/tools` is empty, so the strict-routing implementation is preserved exactly, and all migrated fixture content arrives via the original commits unchanged. evidence: .agentsflower/tools/route.py .agentsflower/tests/test_approval.py
- C-02: pass - full suite green on branch HEAD 25f956b: 642 tests run, 0 failures, 4 skipped (recorded above). evidence: .agentsflower/tests/test_run_task.py
- C-03: pass - worktree clean (`git status --short`, `git diff --check` both empty, no stash); no extra carrier commit was required because the launcher-created start 1d94e7f is the direct base of the chain, so `git reset --hard 25f956b` gives the branch the complete scope in the original commits: `git diff 1d94e7f..HEAD --stat` lists exactly 9 files (route.py, run_task.py, tick.py, test_approval.py, test_endcheck.py, test_routing_core.py, test_routing_scheduler.py, test_run_task.py, test_scenarios.py), all inside Allowed files. evidence: .agentsflower/tools/route.py .agentsflower/tests/test_endcheck.py
Question or reason: -
Found, not fixed:
- none
Proposed memory updates:
- none

