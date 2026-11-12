# T-290: Review dashboard snapshot (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Verifies: T-269 @ 8bd023b8e73d37a98662721fa598309d640c30b8
Independent check: none - independent reviewer

## Goal

Independent code review of T-269's artifact at the exact SHA `8bd023b8e73d37a98662721fa598309d640c30b8`
in a fresh detached checkout. This is REVIEW, not functional testing:
read the diff closely and judge scope fidelity, regression coverage
quality, and hidden behavior. Report findings; do not modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - changes only inside snapshot.py and its
  test file; nothing else changed.
- [ ] R-02: No weakened or deleted tests; new SnapshotTests genuinely
  drive save/restore and assert per-view asset completeness.
- [ ] R-03: Completeness logic is real: SOURCES/PAGES actually enumerate
  every template/CSS/JS the three live views reference - no hardcoded
  subset that would silently go stale.
- [ ] R-04: Restore safety: missing sources skip with an explicit note,
  never a partial/corrupt swap; old-version compatibility intact.
- [ ] R-05: No hidden behavior: no unrelated edits, no debug leftovers,
  no commented-out logic, no file removals outside the snapshot domain.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: partial
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"` -> pass (48 passed / 0 failed)
- `git diff --check` -> pass (exit 0; supplementary `git diff --check 8bd023b^ 8bd023b` on the commit range also clean)
Criteria:
- R-01: pass - numstat of the verified SHA shows only .agentsflower/dashboard/snapshot.py (21+/6-) and .agentsflower/tests/test_dashboard.py (70+/0-); no other files touched, no removals - evidence: .agentsflower/tasks/.runtime/T-290.evidence/T-290.checks.txt
- R-02: partial - read strictly, "genuinely drive save/restore" means both functions exercised: the test diff is purely additive (nothing weakened or deleted) and SnapshotTests really call save() against redirected HERE/OUT/VERS with exact version-dir and byte-identical content assertions, but no test calls snapshot.restore(); the diff's new skip-missing restore branch has zero committed regression coverage (exercised manually in a temp dir instead)
- R-03: pass - render() in build.py reads exactly the 3 templates and inlines exactly the 6 css/js assets SOURCES names; the consistency test derives each view's expected asset set from the live templates' /*X_Y*/ markers rather than a hardcoded list, so a view gaining an asset without a SOURCES update fails the test - evidence: .agentsflower/tasks/.runtime/T-290.evidence/T-290.diff.txt
- R-04: pass - temp-dir restore of a pre-roadmap version: per-file "not in v1-..., left unchanged: <f>" notes, current roadmap.* sources kept untouched, before-restore snapshot saved first, rebuild ran, no crash and no silent partial swap (save-time gaps also land in NOTE.txt) - evidence: .agentsflower/tasks/.runtime/T-290.evidence/T-290.restore-sim.txt .agentsflower/tasks/.runtime/T-290.evidence/T-290.restore-sim.py
- R-05: pass - every hunk is snapshot-domain (docstring, SOURCES/PAGES extension, save() missing-report + NOTE.txt record, restore() existence check, additive tests); no debug leftovers, commented-out logic, unrelated edits or file removals - evidence: .agentsflower/tasks/.runtime/T-290.evidence/T-290.diff.txt
New defects (outside the task):
- none introduced by the diff; pre-existing nit inside a touched file: the snapshot.py usage lines still say `.agentflow/dashboard/...` (missing the 's' of .agentsflower) on lines the diff did not touch
- residual risk for the record: restoring a pre-roadmap version leaves out/roadmap.html plus the current roadmap.* sources in place, so the served dashboard is mixed-version (index/graph old, roadmap current); that is the documented "left unchanged" semantics with an explicit per-file note, but a rebuild cannot regenerate what the old build.py does not know
Cannot verify, needs:
- nothing - review done on the exact SHA in a clean detached checkout; restore exercised in a disposable temp dir, the worktree untouched and clean
Proposed memory updates:
- none
