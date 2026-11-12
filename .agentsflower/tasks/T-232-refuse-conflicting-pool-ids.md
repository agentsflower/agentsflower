# T-232: Refuse conflicting task-pool IDs (F01a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-232-refuse-conflicting-pool-ids
Worktree: E:/Projects/AgentFlow/worktrees/t-232-refuse-conflicting-pool-ids
Resume: none

## Goal

`register_task_pool` in `studio.py` accepts a task pool whose IDs collide
with existing task records, overwriting or silently reusing them. Registering
a pool that reuses an existing task ID with DIFFERENT contract content must
be refused BEFORE any state write; the existing task's status, Result and
SHA must be preserved untouched. Identical re-registration semantics are
T-233's concern - this task only requires the conflicting-content refusal
path and preserved existing state.

## Read first

- `.agentsflower/tools/studio.py` (`register_task_pool`, its caller near
  line 1059, and how task IDs/records are stored)
- `.agentsflower/tests/test_studio.py` for fixture style

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, task files, state files, remotes, pushes, deployment.
- Do not change what counts as a valid new pool beyond the conflict refusal.

## Acceptance criteria

- [ ] P-01: Registering a pool reusing an existing ID with different
  contract content is refused before any write; the refusal is surfaced to
  the caller (nonzero/error path, clear message naming the conflicted ID).
- [ ] P-02: After the refusal, the existing task's status, Result section
  and SHA are byte-identical to before the call.
- [ ] P-03: A pool with all-new IDs still registers normally.
- [ ] P-04: Regression coverage executes nonzero cases: conflicting-ID
  refusal, preserved existing record, clean all-new registration.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
