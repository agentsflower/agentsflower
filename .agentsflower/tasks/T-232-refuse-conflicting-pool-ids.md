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
Outcome: completed
Change: 0bc6a02353746317f2c964fe6f0303477ea104b2 on t-232-refuse-conflicting-pool-ids
Files:
- .agentsflower/tools/studio.py - register_task_pool restructured into normalize -> conflict-check -> write phases; a pool reusing an existing task ID whose generated contract header (ledger.header, the requirements-hash domain) differs from the existing T-NNN*.md file, or whose ID has a ledger row but no comparable file, returns ok:False naming the conflicted IDs before any file write or ledger mutation; identical re-registration unchanged (T-233); synthesize caller surfaces registration_error
- .agentsflower/tests/test_studio.py - test_batch_register_pool_refuses_conflicting_existing_ids covers refusal, preserved record, clean registration
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (130 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> fail (700 passed / 1 failed, 6 skipped) - only test_install.test_git_init_dry_run_creates_nothing; fails identically on the unmodified main checkout, pre-existing and outside Allowed files
- `git diff --check` -> pass
Criteria:
- P-01: pass - conflicting pool refused before any write; endpoint returns 400 with ok:False and "Task pool refused: conflicting existing task IDs: T-201"; non-conflicting sibling T-202 in the same pool not written (test_studio.py test_batch_register_pool_refuses_conflicting_existing_ids)
- P-02: pass - test asserts byte-identical task file (including appended Outcome/Change SHA lines) and byte-identical ledger after refusal
- P-03: pass - all-new pool registers 200 with registered=[T-202] and task file created
- P-04: pass - nonzero refusal, preserved existing record, and clean all-new registration all exercised in the new test
Found, not fixed:
- test_install.test_git_init_dry_run_creates_nothing fails on this machine's baseline (dry-run plan lists git init/add/create actions but no "git commit" action); unrelated to register_task_pool and outside Allowed files - candidate for known-issues.md
Proposed memory updates:
- .agentsflower/state/known-issues.md - 2026-11-12: test_install.test_git_init_dry_run_creates_nothing fails pre-existing on Windows baseline (dry-run plan lacks "git commit" action); observed while T-232 full-suite check

