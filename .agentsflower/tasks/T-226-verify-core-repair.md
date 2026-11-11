# T-226: Independently verify core repair

Role: tester
Tool: devin
Model: swe-2-max, effort=max
Routing exception: User-approved temporary Stage 9 repair exception on Devin max, 2026-11-11.
Stage: 9
Depends on: none
Verifies: T-224 @ 7944218324648739e95815dad477e4ad78735f9b
Independent check: none - independent reviewer

## Goal

Review this exact core artifact in a fresh detached checkout and session.
The original Developer spent time on broad discovery; this review must focus
on the behavioral cases below. Tests alone cannot prove the changes: reproduce
the reported failures using disposable fixtures and report the worst verdict.
Do not change code or the Developer worktree. Remaining package/CLI/Windows/
provider/discovery changes belong to T-225 and are outside this core review.

## Read first

- `E:/Projects/AgentFlow/code/.agentsflower/tasks/T-224-finish-preserved-core-repair.md`
- `.agentsflower/tools/install.py`
- `.agentsflower/tools/route.py`
- `.agentsflower/tools/plan_route.py`
- `.agentsflower/tools/gate.py`
- `.agentsflower/tools/tick.py`

## Allowed files

- `.agentsflower/tools/`
- `.agentsflower/tests/`
- `.agentsflower/docs/stage-revalidation.md`
- `.agentsflower/state/decisions.md`
- `.agentsflower/VERSION`
- `.github/workflows/ci.yml`
- `AGENTS.md`
- `CHANGELOG.md`

## Do not touch

- All source, tests, settings, branches, Developer worktree and existing installations.
- Do not commit. Only write the Result in this task and review evidence in the granted folder.

## Acceptance criteria

- [ ] V-01: Independently exercise legacy migration with project-owned state, tasks and managed MCP pointers, idempotence, injected failure recovery and unrelated files excluded from initial commit. Confirm the committed tests genuinely cover the new migration behavior.
- [ ] V-02: Reproduce valid Jev responses where A is its top choice and policy selects B. Include probabilities A=0.99/B=0.01 with confidence 0.98, A=0.98/B=0.02 with confidence 0.96, and A=0.96/B=0.04 with confidence 0.92. Effort is high with high confidence. Neither route.py nor plan_route.py may claim high automatic certainty for B by borrowing A's confidence. An arbitrary cutoff catching only the 1% fixture fails this criterion.
- [ ] V-03: Verify malformed/missing API fields, nonfinite values and missing request ID fail with persisted diagnostics. Medium-band evidence must require explicit confirmation bound to the exact assessment and contract. Verify planning floor, role/date restrictions, and stale-contract refusal.
- [ ] V-04: Verify actual worker instruction paths exist, a Tester on an old SHA requires a new review, canonical/legacy task-history audit detects ordinary prohibited edits, and historical stage equivalents are explicit/auditable with failing cases preserved.
- [ ] V-05: Run the focused checks and full suite, verify the full SHA, clean isolated checkout and source scope, and compare the claimed release metadata with the commit. Report any absent regression coverage or limitation honestly. Do not treat unfinished T-225 work as completed.

## Checks

- `git rev-parse HEAD`
- `python -m unittest discover -s .agentsflower/tests -p test_install.py`
- `python -m unittest discover -s .agentsflower/tests -p test_routing_core.py`
- `python -m unittest discover -s .agentsflower/tests -p test_plan_route.py`
- `python -m unittest discover -s .agentsflower/tests`
- `git status --short`

## Result
