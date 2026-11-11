# T-198: Migrate approval routing fixture to mandatory Jev evidence

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Backup Tool: devin
Backup Model: swe-2-max, effort=max
Routing exception: Human authorized an auditable worker launch on Devin swe-2-high/max on 2026-11-03; this does not weaken mandatory Jev enforcement.
Stage: 8
Depends on: none
Independent check: tester
Branch: t-198-migrate-approval-fixture
Worktree: E:/Projects/AgentFlow/worktrees/t-198-migrate-approval-fixture
Resume: none

## Goal

Continue fixture migration from commit `52cb30a` and update only the approval
fixture that still expects exception-only routing admission. Seed valid local
Jev evidence bound to the fixture task so tick dry-run can admit it under the
strict enforcement contract.

## Read first

- `.agentsflower/tasks/T-197-migrate-routing-fixtures.md`
- `.agentsflower/tests/test_approval.py`
- `.agentsflower/tests/test_endcheck.py`
- `.agentsflower/tools/tick.py`
- `.agentsflower/tools/route.py`

## Allowed files

- `.agentsflower/tests/test_approval.py`

## Do not touch

- `.agentsflower/tools/`
- `.agentsflower/state/`
- `.agentsflower/tasks/`
- all production code, release metadata, external repositories, push, tags, deployment

## Setup

Start from or cherry-pick `52cb30a`; preserve all enforcement and prior fixture changes.

## Port

PORT=8923

## Acceptance criteria

- [ ] C-01: Approval fixture seeds valid local Jev evidence and no longer depends on exception-only admission.
- [ ] C-02: Approval-focused test and full suite pass.
- [ ] C-03: No production enforcement code changes; worktree is clean with one successor commit.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_approval.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: 25f956b on t-198-migrate-approval-fixture
Files:
- `.agentsflower/tests/test_approval.py` - `ApprovalTests.setUp` now seeds a routed disposable
  project: `docs/model-options.json` with a `codex`-named option (the fixture tool's default
  model) plus a `test_endcheck.route_ok(flow, "T-001", task)` record - a provenance-bearing ok
  assessment bound to the fixture's requirementsHash. `import test_endcheck` added via the
  tests-dir sys.path convention used by test_scenarios/test_run_task. The `Routing exception:`
  header stays as a recorded note, matching the T-197 fixture pattern.
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_approval.py"` -> pass (5 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> pass (642 passed / 0 failed / 4 skipped)
- `git diff --check` -> pass (clean)
Criteria:
- C-01: pass - the seeded `T-001.route.json` assessment (status ok, band high, requestId
  `req_fixture`, requirementsHash of the written fixture contract) is what tick's dry-run
  `assessment_problems` now admits; before the change tick reported
  `needs: routing admission: no recorded routing assessment` despite the exception line.
- C-02: pass - focused approval test (5) and full suite (642) pass; no failures.
- C-03: pass - `git diff 5cd5ec2 HEAD -- .agentsflower/tools` is empty (enforcement and T-197
  fixture work preserved on the 52cb30a base); worktree clean with one successor commit 25f956b.
Found, not fixed:
- none
Proposed memory updates:
- none

