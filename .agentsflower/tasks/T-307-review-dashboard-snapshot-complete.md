# T-307: Review dashboard snapshot completeness (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-269 @ 7505559086ab6b38f52fefabdabd9a866157a25f
Independent check: none - independent reviewer

## Goal

Independent code review of T-269's artifact at the exact SHA `7505559086ab6b38f52fefabdabd9a866157a25f` in a
fresh detached checkout. This is REVIEW, not functional testing: read the
diff closely and judge scope fidelity, regression coverage quality, and
hidden behavior. Report findings; do not modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - every changed file is inside the task's
  Allowed list; nothing else changed.
- [ ] R-02: No weakened or deleted tests; new coverage asserts real
  behavior (not just shapes) for each acceptance criterion.
- [ ] R-03: The mechanism is correct for the stated defect - verified
  against the code/spec, not assumed; adjacent paths preserved.
- [ ] R-04: Error handling and classification preserved: failure shapes
  identical to before the change.
- [ ] R-05: No hidden behavior: no unrelated edits, no debug leftovers,
  no commented-out logic, no new network/destructive calls.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"` -> pass (50 passed / 0 failed) - evidence: .agentsflower/tasks/.runtime/T-307.evidence/test-dashboard.txt
- `git diff --check` -> pass (empty output, exit 0; also clean for 7505559~1..7505559) - evidence: .agentsflower/tasks/.runtime/T-307.evidence/diff-check.txt
Criteria:
- R-01: pass - `git show --stat 7505559` lists exactly .agentsflower/dashboard/snapshot.py (+35/-10 region) and .agentsflower/tests/test_dashboard.py (+105); both in the task's Allowed list, nothing else changed - evidence: .agentsflower/tasks/.runtime/T-307.evidence/diff-stat.txt
- R-02: pass - the test diff is purely additive (no removed lines); the 5 new SnapshotTests assert real behavior: exact file-set + byte equality of saved sources, live templates' /*MARKER*/ assets required in SOURCES, missing file/page strings on stdout and in NOTE.txt, restore() invoked with skip-missing asserting unchanged content + one "left unchanged" line per file + before-restore snapshot contents, docstring path assertions - evidence: .agentsflower/tasks/.runtime/T-307.evidence/full-diff.txt
- R-03: pass - verified against build.py render(): it builds exactly index/graph/roadmap.html from the three templates and inlines the six marker assets (filterbar.css/js, common.css/js, roadmap.css/js); SOURCES now covers all three templates + all six assets + build.py and PAGES all three outputs; restore() skip-missing guard matches the stated defect (a pre-roadmap version lacks roadmap.* so bare copy2 would raise FileNotFoundError); version lookup, before-restore save, build subprocess and list output untouched - evidence: .agentsflower/tasks/.runtime/T-307.evidence/template-markers.txt
- R-04: pass - `sys.exit("version ... not found; see list")` unchanged; copy2 errors on present files unchanged; save() already skipped absent files before, so reporting them adds no swallowed failure; the restore() FileNotFoundError path that disappeared was the defect itself - evidence: .agentsflower/tasks/.runtime/T-307.evidence/full-diff.txt
- R-05: pass - full 130-line diff read; docstring .agentflow->.agentsflower edits are required by D-06; NOTE.txt missing-line is required by D-03; no debug leftovers, no commented-out logic, no new network/destructive calls (subprocess build.py is pre-existing) - evidence: .agentsflower/tasks/.runtime/T-307.evidence/full-diff.txt
New defects (outside the task):
- none; observations only: lst() prints NOTE.txt inline so a missing-line note now wraps a `list` row (cosmetic, introduced by the required D-03 note); dashboard docs (README.md, UI-RULES.md, mockups/) remain unsnapshotted, consistent with the documented version definition; test_install.py::test_git_init_dry_run_creates_nothing fails identically at the reviewed SHA on this host (environmental - %TEMP% inside the C:\Users\Win10Pro git repo), confirming the developer's pre-existing-failure claim
Cannot verify, needs:
- nothing
Proposed memory updates:
- none
