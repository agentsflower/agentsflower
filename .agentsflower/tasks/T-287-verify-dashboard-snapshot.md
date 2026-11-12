# T-287: Verify dashboard snapshot complete (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=medium
Stage: 10
Depends on: none
Verifies: T-269 @ 8bd023b8e73d37a98662721fa598309d640c30b8
Independent check: none - independent verifier

## Goal

Independently verify T-269's artifact at the exact SHA
`8bd023b8e73d37a98662721fa598309d640c30b8` in a fresh detached checkout
and session. T-269 completed `.agentsflower/dashboard/snapshot.py`
coverage (F17a): snapshots capture index + graph + roadmap with
consistent templates/CSS/JS and report gaps explicitly.

Procedure, fixed: (1) read snapshot.py's CLI/save entry to learn how a
snapshot is produced (or drive it via the test file's fixtures); (2)
produce a snapshot and list the captured tree -> index, graph and
roadmap views all present with their referenced assets; (3) remove or
rename one view's source in a fixture and reproduce -> explicit gap
report (stdout and/or NOTE.txt), no silent partial; (4) restore an
older pre-roadmap version fixture -> skips absent files with a clear
note, no crash; (5) run the Checks.

## Acceptance criteria

- [ ] V-01: Generated snapshot contains index + graph + roadmap with
  every referenced asset present.
- [ ] V-02: The three views use one consistent template/CSS/JS asset
  set (per the live templates' references).
- [ ] V-03: Missing view source -> explicit gap report, not silent
  partial output.
- [ ] V-04: `python -m unittest discover -s .agentsflower/tests -p
  "test_dashboard.py"` passes; `git diff --check` clean; the known
  environmental test_install.py failure is not a defect of this
  artifact.
- [ ] V-05: Mutation check - in the disposable checkout, drop one view
  from SOURCES/PAGES and confirm the completeness tests FAIL; restore
  and confirm green.
- [ ] V-06: Pre-fix baseline - at the artifact's parent commit, a
  generated snapshot omits the roadmap view (the defect); show
  before/after evidence.
- [ ] V-07: Restore roundtrip - snapshot the live dashboard, restore it
  into a second location, and verify the restored views are
  byte-complete and navigable (no missing asset references).

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"` -> pass (48 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> fail (703 ran / 1 failed / 6 skipped) - sole failure test_install.py::test_git_init_dry_run_creates_nothing is environmental, not a defect of this artifact (see V-04)
- `git diff --check` -> pass (clean on the worktree and on `git diff --check 787f042..HEAD`)
Criteria:
- V-01: pass - `build.py --demo` produced out/{index,graph,roadmap}.html; `snapshot.py save t287-verify` captured v1-20261112-1811-t287-verify with all 10 SOURCES + 3 PAGES, each SHA-256-equal to the live file; every /*MARKER*/ asset each live template references is in the version - .agentsflower/tasks/.runtime/T-287.evidence/v01-version-tree.txt, v01-v02-integrity.txt, v01-snapshot-save.txt
- V-02: pass - per-view referenced sets derived from the live templates (index<-common/filterbar/template, graph<-common/filterbar/graph_template, roadmap<-common/filterbar/roadmap.*) are all fully present in one captured set; zero unresolved /*MARKER*/ placeholders in the captured pages; the only non-resolving hrefs are runtime `${esc(...)}` project-file links (task files/plan), which are not snapshot assets - .agentsflower/tasks/.runtime/T-287.evidence/v01-v02-integrity.txt
- V-03: pass - fixture with roadmap_template.html and out/roadmap.html removed: stdout `missing from snapshot: roadmap_template.html, out/roadmap.html`, NOTE.txt records `missing: ...`, `snapshot.py list` shows the gap - explicit report, not silent partial - .agentsflower/tasks/.runtime/T-287.evidence/v03-gap-stdout.txt, v03-gap-note.txt
- V-04: pass - test_dashboard.py 48/48 green; full suite 703 ran/1 failed/6 skipped, sole failure test_git_init_dry_run_creates_nothing reproduced here with confirmed environmental cause (C:\Users\Win10Pro\.git exists; %TEMP% resolves inside that repo, `git rev-parse --verify HEAD` in %TEMP% returns b43d5b7, so the --git-init dry run plans no `git commit`) - same failure and root cause T-267/T-269 reported on main; `git diff --check` clean - .agentsflower/tasks/.runtime/T-287.evidence/check-test-dashboard.txt, check-full-suite.txt
- V-05: pass - in the disposable checkout, SOURCES/PAGES were reverted to drop roadmap_* and roadmap.html: test_dashboard.py FAILED (1 failure + 2 errors, all three SnapshotTests trip); snapshot.py restored byte-identical (git diff vs HEAD empty), suite green 48/48 again - .agentsflower/tasks/.runtime/T-287.evidence/v05-mutated-fail.txt, v05-restored-green.txt
- V-06: pass - parent-commit (787f042) snapshot.py run in a fixture where roadmap_template.html, roadmap.css, roadmap.js and out/roadmap.html all exist produced a 10-file version with index+graph only and no warning (the defect); the artifact at 8bd023b produces a 14-file version covering all three views - .agentsflower/tasks/.runtime/T-287.evidence/v06-parent-save.txt, v06-parent-tree.txt vs v01-version-tree.txt
- V-07: pass - fixture A: real `build.py` + `snapshot.py save` (v1-...-roundtrip-src); restored as v3 into fixture B (a second .agentsflower copy with common.js deleted and template.html corrupted first): all 10 restored sources SHA-256-equal to the version, rebuilt out/{index,graph,roadmap}.html present, self-contained (no unresolved markers), view cross-links resolve within the version dir; rebuilt-vs-saved page diff is limited to volatile embedded fields (project path/name, generated timestamp); saved pages byte-equal to fixture-A out/ at save time. Pre-roadmap restore additionally verified: `restore v1` on a version lacking roadmap_* prints `not in v1-preroadmap, left unchanged: roadmap_template.html|roadmap.css|roadmap.js`, rebuilds, exits 0 - .agentsflower/tasks/.runtime/T-287.evidence/v07-fxa-build.txt, v07-fxa-save.txt, v0x-preroadmap-restore.txt, v07-restore.txt, v07-roundtrip-verify.txt
New defects (outside the task):
- none
Cannot verify, needs:
- nothing - all checks ran locally (AGENTFLOW_TARGET=local)
Proposed memory updates:
- known-issues.md: the T-267/T-269 proposal stands and is independently confirmed a third time here - test_install.py::test_git_init_dry_run_creates_nothing fails on this host because %TEMP% sits inside the C:\Users\Win10Pro git repository (HEAD b43d5b7), so install.py's --git-init dry-run `rev-parse --verify HEAD` finds the parent repo HEAD and plans no `git commit`; consider fixing the test to run its dry-run outside any parent repo (or asserting on the plan conditionally) rather than only recording the flake
