# T-455: Normalize the dashboard demo golden comparison to TZ-ambient instants

Role: developer
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-455-dashboard-demo-tz-fixture
Worktree: E:/Projects/AgentFlow/worktrees/t-455-dashboard-demo-tz-fixture

## Goal

`test_dashboard.test_demo_task_fields_match_pre_roadmap_build` fails deterministically on this box in winter (DST-off): GOLDEN_DEMO pins `+03:00` ISO strings while datetime fields such as `createdAt` are rendered in the machine's current local offset (`+02:00`) - same instant, different string. This single ambient fixture flake fails every full-suite `gate.py verify` on this machine and currently walls both ready merges (T-449 @ e77ebae, T-446 @ 510c07b) plus every later developer acceptance whose Checks are the unscoped suite. Normalize the comparison so it is independent of the machine's local timezone/DST state - compare instants, not rendered strings, the direction T-449's Result already proposed. Do NOT merely re-pin the golden strings to the current seasonal offset: that re-breaks half a year later and will be rejected.

Human mandated this task 2026-12-06 (questions.md, ambient-flake decision, option A). Release bookkeeping (CHANGELOG/VERSION/decisions) stays centralized in T-376.

## Read first

- `.agentsflower/tests/test_dashboard.py` (`test_demo_task_fields_match_pre_roadmap_build`, GOLDEN_DEMO, the `_iso_dt` helper usage near line 1113)
- `.agentsflower/dashboard/build.py` (read-only: which payload fields are rendered locally vs copied verbatim from fixture input)
- `.agentsflower/state/known-issues.md` (2026-12-05 entry on this flake) and T-449's Result "Proposed memory updates"

## Allowed files

- `.agentsflower/tests/test_dashboard.py`

## Do not touch

- `.agentsflower/dashboard/` rendering code - localtime rendering is intended product behavior for a human-facing dashboard. If the investigation instead shows a genuine rendering defect (not a fixture artifact), stop and report `blocked` with the evidence; do not expand scope.
- Everything else: other tools, other test files, state files, `CHANGELOG.md`, `.agentsflower/VERSION`, `.agentsflower/state/decisions.md`, remotes, pushes.

## Acceptance criteria

- [ ] Z-01: `test_demo_task_fields_match_pre_roadmap_build` passes deterministically on this box in its current winter (DST-off) state, and the full unittest suite reports 0 failures (down from exactly 1 - the flake).
- [ ] Z-02: the fix is instant-based comparison (or an equivalently TZ-ambient-independent construction), not a re-pinning of golden strings to the machine's current seasonal offset: golden expectations still carry the original pinned instants (or epoch-comparable values) and the comparison logic itself is offset-independent. Discrimination evidence recorded in the Result: same test fails pre-fix and passes post-fix on the same box state.
- [ ] Z-03: the audit covers the whole ambient-TZ class inside this file's golden comparisons (every locally-rendered datetime field, not only the observed `createdAt`); strings copied verbatim from fixture input that never re-render may stay verbatim, with the rendered-vs-copied distinction explained in the Result.
- [ ] Z-04: no other test's behavior changes: the suite failure count moves 1 -> 0 with no other movement in pass/skip counts beyond the fixed assertion.

## Checks

- `python -m unittest discover -s .agentsflower/tests` - Z-01, Z-04
- `git diff --check` - hygiene

## Result
