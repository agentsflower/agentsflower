# T-457: Verify dashboard demo TZ fixture normalization (functional tester)

Role: tester
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-455
Independent check: none
Branch: t-457-verify-t455-functional
Worktree: E:/Projects/AgentFlow/worktrees/t-457-verify-t455-functional
Resume: none
Verifies: T-455 @ 81f775f076b76dfc2bbf6a972020d47b2b5a5aa8

## Goal

Independently verify T-455 artifact 81f775f076b76dfc2bbf6a972020d47b2b5a5aa8 end
to end: `test_demo_task_fields_match_pre_roadmap_build` must be independent of
the machine's local timezone/DST state. In a disposable checkout of that SHA:
(1) run the target test and record output; (2) discrimination: run the same test
at the parent SHA 81f775f^ on this box - it must fail with the ambient-offset
signature; (3) independence proof beyond today's seasonal offset: build your own
mini-driver (in the OS temp dir or the evidence folder, never inside the checked
tree) that feeds the new normalizer (`_instant` and friends) pairs of offset-ISO
strings for the same instant rendered under different offsets (+00:00, +03:00,
+09:00) and asserts they compare equal, plus different instants and asserts
unequal - the offset must not enter the comparison; (4) run the task's Checks
verbatim in the checkout: the full suite must report 0 failures (the flake was
the only failure on this box).

## Read first

- `.agentsflower/tasks/T-455-dashboard-demo-tz-fixture.md` (contract under test, Result at 81f775f076b76dfc2bbf6a972020d47b2b5a5aa8)
- `.agentsflower/tests/test_dashboard.py` (`test_demo_task_fields_match_pre_roadmap_build`, `_instant`, `_local_date`, GOLDEN_DEMO)
- `.agentsflower/dashboard/build.py` (which payload fields are rendered locally vs copied verbatim)
- `.agentsflower/state/known-issues.md` (2026-12-05 ambient-flake entry)

## Allowed files

- `.agentsflower/tasks/.runtime/T-457.evidence/` (evidence output only; name files `T-457.*`)

## Checks

- `python -m unittest discover -s .agentsflower/tests` (in a checkout of 81f775f076b76dfc2bbf6a972020d47b2b5a5aa8)

## Acceptance criteria

- V-01: [functional] `test_demo_task_fields_match_pre_roadmap_build` passes at the artifact on this box in its current DST-off state - record the command and outcome
- V-02: [functional] discrimination: the identical test at 81f775f^ fails on this box with the ambient-offset signature (rendered `+02:00` vs golden `+03:00` on the same instant) - record both outcomes
- V-03: [functional] the normalizer is offset-independent: own driver shows same-instant strings under three different offsets compare equal and different instants compare unequal - record the driver and its output
- V-04: [functional] the full suite at the artifact reports 0 failures; movement vs the documented baseline is exactly the fixed flake (no other pass/skip/fail movement)

## Result

<!-- Result lines: keep `evidence:` last on a line, only claimed paths after it;
     every claimed path must sit inside `.agentsflower/tasks/.runtime/T-457.evidence/`
     and be named `T-457.*`. Never put bare `N/N` tokens on an `evidence:` line. -->
Outcome: completed
Verdict: pass
Method: disposable detached-HEAD checkout of 81f775f076b76dfc2bbf6a972020d47b2b5a5aa8 (HEAD verified,
tree clean apart from the pre-existing untracked graft/ tooling dir). The parent-side discrimination ran
in a `git archive c686dcf` export under the OS temp dir (full tree at 81f775f^, no git state touched; the
export's test file carries no _instant/OFFSET_ISO, confirming the pre-fix state). The offset-independence
driver is my own file in the evidence folder, loading the artifact's test module by path. Box note: the
local zone renders +01:00 today (winter); the demo fixture instants (Oct 2026, still summer time) render
+02:00, so the documented ambient signature applies unchanged.
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (946 ran / 0 failed, 6 skipped, 643.8s, in the 81f775f checkout)
Criteria:
- V-01: pass - `python -m unittest discover -s .agentsflower/tests -k test_demo_task_fields_match_pre_roadmap_build` at 81f775f on this box in its current DST-off state: Ran 1 test, OK. evidence: .agentsflower/tasks/.runtime/T-457.evidence/T-457.v01-target-test.txt
- V-02: pass - identical test at 81f775f^ (c686dcf, git-archive export in OS temp) fails with `AssertionError: '2026-10-10T11:00:00+02:00' != '2026-10-10T12:00:00+03:00'`, task T-101 field 'createdAt' - the documented ambient-offset signature (rendered +02:00 vs golden +03:00 on the same instant); the same test at the artifact is OK (V-01). evidence: .agentsflower/tasks/.runtime/T-457.evidence/T-457.v02-parent-test.txt
- V-03: pass - my driver feeds `_instant` the same instant rendered under +00:00, +03:00 and +09:00 (all pairs equal, flat and nested dict/list), different instants (+1s; same wall clock under different offset) compare unequal, `_local_date` agrees across the three renderings, naive/non-ISO strings stay verbatim - the offset never enters the comparison; all 11 assertions PASS. evidence: .agentsflower/tasks/.runtime/T-457.evidence/T-457.driver.py .agentsflower/tasks/.runtime/T-457.evidence/T-457.v03-driver-output.txt
- V-04: pass - full suite at 81f775f reports 946 tests ran, 0 failures, 6 skipped; versus the documented baseline (exactly 1 failure - this flake, known-issues 2026-12-05) the only movement is the fixed test, matching the developer's post-fix counts. evidence: .agentsflower/tasks/.runtime/T-457.evidence/T-457.v04-full-suite.txt
New defects (outside the task):
- none observed.
Cannot verify, needs:
- nothing; every criterion ran on this box.
Proposed memory updates:
- none needed; the T-455 Result already proposes the known-issues closure for the 2026-12-05 ambient-flake entry.
