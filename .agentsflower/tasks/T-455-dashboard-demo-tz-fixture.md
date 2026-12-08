# T-455: Normalize the dashboard demo golden comparison to TZ-ambient instants

Role: developer
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-455-dashboard-demo-tz-fixture
Worktree: E:/Projects/AgentFlow/worktrees/t-455-dashboard-demo-tz-fixture
Resume: c686dcf583f6cb5198348966e68ace6185e885af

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
Outcome: completed
Change: 81f775f on t-455-dashboard-demo-tz-fixture
Files:
- .agentsflower/tests/test_dashboard.py - added OFFSET_ISO/_instant/_local_date helpers; test_demo_task_fields_match_pre_roadmap_build now compares offset-aware ISO strings as epoch instants and derives the `created`/`updated` date expectations from the pinned instants rendered in the machine's local offset
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (946 ran / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- Z-01: pass - the test passes on this box in its current winter (DST-off, +02:00) state; the full suite reports 0 failures (was exactly 1: this flake, per known-issues 2026-12-05 and the pre-fix run below)
- Z-02: pass - instant-based comparison, not a re-pin: GOLDEN_DEMO keeps its original `+03:00` strings; `_instant` converts every offset-aware ISO string on both sides via `_iso_dt().timestamp()` before comparing, so the rendered offset never enters the comparison. Discrimination recorded on this box: with the change stashed, the same test fails at baseline (`AssertionError: '2026-10-10T11:00:00+02:00' != '2026-10-10T12:00:00+03:00'`, task T-101 field 'createdAt'); restored, it passes
- Z-03: pass - ambient-TZ audit of this file's golden comparisons: inside `tasks`, the locally rendered values are `createdAt`, `endAt`, `timeline`, `work` (offset ISO, compared as instants via the generic `_instant` recursion) plus `created`/`updated` (`YYYY-MM-DD` slices of `days(n)` local renders, now recomputed from the pinned `createdAt`/`endAt` instants in the machine's own offset, with `updated` = endAt date for final rows and createdAt+2d for the rest, matching `days(i+2)[:10]`); at top level `edges.t0`, `commits[*][0]` and `pings` are the same `days(n)` renders covered by `_instant`; `metrics` carries no datetimes and passes through untouched. GOLDEN_TASKS has no ambient-TZ surface: `created`/`updated` are verbatim `[:10]` copies of fixture frontmatter and `c0` is a literal
- Z-04: pass - only the demo-golden test's assertions changed plus two module-level helpers used solely by it; suite movement is the fixed assertion only (946 tests, 0 failures, 6 skips)
Found, not fixed:
- untracked `graft/` index directory sits in the worktree (tooling artifact, outside Allowed files; left out of the commit)
Proposed memory updates:
- known-issues: the 2026-12-05 ambient-TZ flake entry is fixed by this commit (instant-based golden comparison); the full suite is green on this box again, so the verify wall in front of T-449 (e77ebae) and T-446 (510c07b) is lifted
