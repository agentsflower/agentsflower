# T-458: Review dashboard demo TZ fixture normalization (review tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-455
Independent check: none
Branch: t-458-review-t455
Worktree: E:/Projects/AgentFlow/worktrees/t-458-review-t455
Resume: none
Verifies: T-455 @ 81f775f076b76dfc2bbf6a972020d47b2b5a5aa8

## Goal

Independently review T-455 artifact 81f775f076b76dfc2bbf6a972020d47b2b5a5aa8 by
checklist in a disposable checkout: (1) `git show
81f775f076b76dfc2bbf6a972020d47b2b5a5aa8` - only `.agentsflower/tests/test_dashboard.py`
changed, inside its Allowed files; (2) the helpers make the comparison
offset-independent: `_instant` converts every offset-aware ISO string on both
the actual and the expected side to an epoch instant before comparing, so the
rendered local offset never enters the comparison; (3) the `created`/`updated`
expectations are recomputed from the pinned instants in the machine's local
offset with the same semantics build.py uses (`days()` local renders; `updated`
= `endAt` date for final rows, `createdAt`+2d for the rest); (4) no re-pin:
GOLDEN_DEMO keeps its original `+03:00` instants verbatim; (5) the ambient-TZ
audit covers the whole class in this file (every locally rendered datetime
field), and fields copied verbatim from fixture input were correctly left
alone; (6) run the task's Checks in the checkout and record results.

## Read first

- `.agentsflower/tasks/T-455-dashboard-demo-tz-fixture.md` (contract under test, Result at 81f775f076b76dfc2bbf6a972020d47b2b5a5aa8)
- `.agentsflower/tests/test_dashboard.py` (the diff under review: `_instant`, `_local_date`, the updated test)
- `.agentsflower/dashboard/build.py` (`days()` rendering and which fields are copied verbatim)

## Allowed files

- `.agentsflower/tasks/.runtime/T-458.evidence/` (evidence output only; name files `T-458.*`)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"` (in a checkout of 81f775f076b76dfc2bbf6a972020d47b2b5a5aa8)

## Acceptance criteria

- R-01: [review] only `test_dashboard.py` changed and it stays inside the task's Allowed files; nothing under `.agentsflower/dashboard/` or any other file was touched
- R-02: [review] `_instant` (or the equivalent construction) makes every offset-aware ISO comparison epoch-based on BOTH sides of the assertion; `created`/`updated` derivation matches build.py's `days()`/endAt/createdAt+2d semantics - cite the lines
- R-03: [review] GOLDEN_DEMO still pins the original `+03:00` instants (no re-pin to the machine's seasonal offset); the new test is discriminating - fails pre-fix, passes at the artifact
- R-04: [review] the ambient-TZ audit is complete for this file: every locally rendered datetime field is covered by the normalization and every verbatim-copied field is correctly identified as such; no other test's behavior changed

## Result

<!-- Result lines: keep `evidence:` last on a line, only claimed paths after it;
     every claimed path must sit inside `.agentsflower/tasks/.runtime/T-458.evidence/`
     and be named `T-458.*`. Never put bare `N/N` tokens on an `evidence:` line. -->
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"` -> pass (57 ran, 0 failed) in a detached checkout of 81f775f076b76dfc2bbf6a972020d47b2b5a5aa8 - evidence: .agentsflower/tasks/.runtime/T-458.evidence/T-458.checks.txt
Criteria:
- R-01: pass - `git show 81f775f076b76dfc2bbf6a972020d47b2b5a5aa8 --stat`: exactly 1 file changed, `.agentsflower/tests/test_dashboard.py` (+32/-2), which is the only entry in T-455's Allowed files; nothing under `.agentsflower/dashboard/` or any other path touched
- R-02: pass - `_instant` (test_dashboard.py lines 856-871) wraps BOTH sides of every assertion: `assertEqual(_instant(new.get(k)), _instant(v))` (line 917) and `assertEqual(_instant(g[name]), _instant(GOLDEN_DEMO[name]))` (line 920); every OFFSET_ISO string converts via `dashboard._iso_dt(...).timestamp()` to epoch seconds, so the rendered local offset never enters the comparison. `created` recomputed as `_local_date(_iso_dt(old["createdAt"]))` (line 913); `updated` recomputed as `_local_date` of the endAt instant, else `_iso_dt(createdAt) + timedelta(days=2)` (lines 915-916). build.py `demo_graph()`: `days(n) = fromtimestamp(base + n*86400).astimezone().isoformat()` (line 1374), `"created": c0[:10], "updated": c1[:10]` and `"endAt": c1 if status in FINAL else None` (lines 1395-1397) - in the fixture endAt==c1 and c1==days(i+2)==createdAt+2d, so both recomputation branches land exactly on `days(i+2)[:10]`; `_local_date(dt)=fromtimestamp(dt.timestamp()).date().isoformat()` (lines 874-875) reproduces `days()[:10]` semantics
- R-03: pass - no re-pin: the GOLDEN_DEMO literal appears in the diff as unchanged context only, and the file still pins 78 `+03:00` instants verbatim with none rewritten to the machine's +02:00/+01:00. Discriminating, verified on this box (CET; October instants render +02:00): the pre-fix file fails `'2026-10-10T11:00:00+02:00' != '2026-10-10T12:00:00+03:00'` on T-101 `createdAt` and under TZ=UTC, yet passes coincidentally under TZ=MSK-3 (ambient==pin) - a pure string flake; the artifact test passes under TZ=UTC, EST5, JST-9, MSK-3, EST5EDT and PST8PDT, and still fails when a golden instant is genuinely shifted one hour (`1791622800.0 != 1791626400.0`), so it is not vacuous - evidence: .agentsflower/tasks/.runtime/T-458.evidence/T-458.prefix-run.txt .agentsflower/tasks/.runtime/T-458.evidence/T-458.tz-matrix.txt .agentsflower/tasks/.runtime/T-458.evidence/T-458.mutation-run.txt
- R-04: pass - ambient-TZ audit complete for this file: inside demo `tasks`, the locally rendered fields are `createdAt`/`endAt` (offset ISO), `timeline`/`work` (nested ISO lists), `created`/`updated` (local `YYYY-MM-DD` slices, recomputed) and `c0` (epoch float, already instant-comparable, passes through verbatim); at top level `edges[*].t0`, `commits[*][0]` and `pings` are `days(n)` renders reached by the generic `_instant` recursion; `metrics` carries no datetimes. Because `_instant` wraps every compared key generically, no locally rendered field can escape normalization. GOLDEN_TASKS/`build_tasks` has no ambient-TZ surface: `created`/`updated` are `[:10]` slices of ledger/git strings (build.py lines 357, 372-373) and `c0` is a literal - verbatim copies correctly left as direct compares, and that test's code is untouched. Full suite for completeness: 946 ran, 0 failed, 6 skipped, matching the dev's claim - evidence: .agentsflower/tasks/.runtime/T-458.evidence/T-458.full-suite.txt
New defects (outside the task):
- Contract nit: the launcher's review worktree is `worktrees/t-455-dashboard-demo-tz-fixture.t-458` while the Task File names `Worktree: E:/Projects/AgentFlow/worktrees/t-458-review-t455`; isolation still holds (detached HEAD @ 81f775f, tree clean after all runs) - cosmetic mismatch only
- Helper nit: `_instant` would raise AttributeError (`None.timestamp()`) on a string that matches OFFSET_ISO but `datetime.fromisoformat` rejects (e.g. month 13); unreachable with real build/golden data and it fails loudly rather than passing vacuously - low-severity robustness note in the new helper
Cannot verify, needs:
- none
Proposed memory updates:
- none new; T-455's own Result already proposes closing the 2026-12-05 ambient-TZ known-issue, and this review confirms that claim on this box (suite 946/0 failed in winter DST-off state, flake discriminated as ambient-only via the MSK-3 coincidence run)
