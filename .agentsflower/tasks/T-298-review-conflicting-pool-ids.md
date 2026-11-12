# T-298: Review conflicting pool IDs (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Verifies: T-232 @ 0bc6a02353746317f2c964fe6f0303477ea104b2
Independent check: none - independent reviewer

## Goal

Independent code review of T-232's artifact at the exact SHA
`0bc6a02353746317f2c964fe6f0303477ea104b2` in a fresh detached checkout.
This is REVIEW, not functional testing: read the diff closely and judge
scope fidelity, regression coverage quality, and hidden behavior.
Report findings; do not modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - every changed file inside the Allowed
  list (studio.py + test_studio.py); nothing else changed.
- [ ] R-02: No weakened or deleted tests; new coverage drives the
  conflict/all-new cases for real.
- [ ] R-03: The conflict check fires BEFORE any write - read the code
  path: no partial pool state can survive a refused registration
  (ordering, not just a flag).
- [ ] R-04: Identical-content re-registration behavior is not
  accidentally broken (T-233's contract owns it; the refusal must
  target different-content only).
- [ ] R-05: No hidden behavior: no unrelated edits, no debug leftovers,
  no commented-out logic, no new unbounded I/O.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (130 passed / 0 failed, 199.8s)
- `git diff --check` -> pass (empty output on the commit and the worktree)
Criteria:
- R-01: pass - `git show --stat 0bc6a023` lists only .agentsflower/tools/studio.py (+63/-10) and .agentsflower/tests/test_studio.py (+95); worktree is a clean detached HEAD at the Verifies SHA, `git status --porcelain` empty - evidence: .agentsflower/tasks/.runtime/T-298.evidence
- R-02: pass - test diff is purely additive (one new test, none removed/weakened); test_batch_register_pool_refuses_conflicting_existing_ids asserts a real 400 + ok:False + error naming T-201, byte-identical task file and ledger after refusal, non-conflicting sibling T-202 neither written nor in the ledger, then T-202 alone registers 200 with registered=[T-202] - evidence: .agentsflower/tasks/.runtime/T-298.evidence
- R-03: pass - prepare loop builds an in-memory `prepared` list only, the conflict-check loop then returns {ok:False} before the write loop runs and before the single ledger save; no partial pool state can survive a refusal (test proves byte-identical file and ledger). Pre-check filesystem effects limited to pre-existing tasks_dir mkdir(exist_ok=True) and ledger load create-if-missing, neither a pool entry - evidence: .agentsflower/tasks/.runtime/T-298.evidence
- R-04: pass - refusal fires only when the ledger header (all content above ## Result) of the generated contract differs from every existing T-NNN task file; identical headers skip the conflict and follow the original overwrite path unchanged; ledger-row-without-file IDs are refused defensively - evidence: .agentsflower/tasks/.runtime/T-298.evidence
- R-05: pass - no unrelated edits, no debug prints, no commented-out logic; new IO is a bounded glob+read of the task-file glob needed for the header comparison; registration_error surfacing in synthesize_tasks_from_chat is required for the refusal to reach that caller - evidence: .agentsflower/tasks/.runtime/T-298.evidence
New defects (outside the task):
- /api/task/synthesize returns HTTP 200 with ok:True plus a registration_error field when registration is refused (result[ok] never set False at studio.py:1043-1064), while /api/task/pool/register returns 400 + ok:False for the same refusal. Surfaced but inconsistently signaled; a caller checking only ok/status misses it on the synthesize path. Pre-existing contract ambiguity, arguably T-233/adjacent scope
- Duplicate IDs inside one incoming pool are not conflict-checked against each other (both pass the check, second overwrites first in the write phase). Pre-existing behavior, outside T-232 scope
- Dev-reported pre-existing failure test_install.test_git_init_dry_run_creates_nothing reproduced on this checkout (dry-run plan lacks a git commit action); install.py/test_install.py are untouched by this diff, so pre-existing by construction
Cannot verify, needs:
- nothing; all criteria verified from code path plus test assertions
Proposed memory updates:
- .agentsflower/state/known-issues.md - 2026-11-12: test_install.test_git_init_dry_run_creates_nothing fails pre-existing on Windows baseline (dry-run plan lists git init/add/create actions but no git commit action); independently reproduced during T-298 review, confirms T-232 dev report
