# T-306: Verify dashboard snapshot completeness (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-269 @ 7505559086ab6b38f52fefabdabd9a866157a25f
Independent check: none - independent verifier

## Goal

Independently verify T-269's artifact at the exact SHA `7505559086ab6b38f52fefabdabd9a866157a25f` in a fresh
detached checkout and session. T-269 completed dashboard snapshot coverage (index, graph, roadmap), explicit gap reporting, safe restore() of older versions, and removed stale .agentflow usage text.

Procedure, fixed: (1) read the changed code and its caller surface at
this SHA; (2) drive the changed behavior with real inputs proving the
fixed semantics; (3) check error/edge paths are unchanged; (4) run the
Checks; (5) mutation check - temporarily break the fix and confirm the
new tests fail, restore, confirm green; (6) pre-fix baseline - drive the
same inputs on the parent commit and show the defect reproduced there;
(7) exercise the real caller chain end-to-end, not only unit seams.

## Acceptance criteria

- [ ] V-01: A generated snapshot contains working index, graph and
  roadmap views - every asset each view references is present.
- [ ] V-02: Asset versions are consistent across the three views (no view
  rendered against a different asset set).
- [ ] V-03: A snapshot produced when one source is missing reports the gap
  explicitly, not silently.
- [ ] V-04: restore() on a version lacking roadmap files restores current
  sources unchanged with per-file notes (skip-missing branch).
- [ ] V-05: No stale .agentflow/dashboard path remains in snapshot.py
  usage text.
- [ ] V-90: Mutation check - temporarily break the fix and confirm the
  new tests fail; restore and confirm green.
- [ ] V-91: Pre-fix baseline - the same inputs on the parent commit
  reproduce the original defect; show before/after evidence.
- [ ] V-92: `git diff --check` clean; the known environmental
  test_git_init_dry_run_creates_nothing failure is not a defect of this
  artifact (documented: temp fixtures sit inside the user-profile git
  work tree on this host, fails identically on the unmodified base).
- [ ] V-93: Caller chain - drive the change through its real entry
  point/caller end-to-end and confirm the fixed semantics reach the
  caller's observable output.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"` -> pass (50 passed / 0 failed)
- `git diff --check` -> pass (exit 0; commit-scoped `git diff --check HEAD^ HEAD` also clean)
Criteria:
- V-01: pass - read as "every referenced asset present + saved pages usable": real `build.py` produced all three pages, real `snapshot.py save t306-full` stored all 10 sources + all 3 pages, every template's /*MARKER*/-referenced asset is in the version; evidence: .agentsflower/tasks/.runtime/T-306.evidence/T-306.verify-snapshot.txt .agentsflower/tasks/.runtime/T-306.evidence/T-306.save.txt
- V-02: pass - every saved source byte-identical to its live counterpart and each saved page byte-identical to the built page, so all three views render against one asset set; evidence: .agentsflower/tasks/.runtime/T-306.evidence/T-306.verify-snapshot.txt
- V-03: pass - real CLI save on a tree missing one source and one page printed "missing from snapshot: ..." on stdout and recorded "missing: ..." in the version note instead of shipping silently; evidence: .agentsflower/tasks/.runtime/T-306.evidence/T-306.gap-save.txt
- V-04: pass - real `restore v900` against a crafted pre-roadmap version saved a before-restore version, printed one "left unchanged" line per absent file, left those files hash-identical, ran the real rebuild; worktree stayed clean; evidence: .agentsflower/tasks/.runtime/T-306.evidence/T-306.restore.txt
- V-05: pass - zero `.agentflow` matches in the touched file; all usage/docstring paths read `.agentsflower/`; evidence: .agentsflower/tasks/.runtime/T-306.evidence/T-306.usage-check.txt
- V-90: pass - reverting the source/page lists to the pre-fix form made 3 new tests fail (2 errors + 1 failure: missing roadmap page, unsaved roadmap template); file restored via git checkout, suite green again 50/50; evidence: .agentsflower/tasks/.runtime/T-306.evidence/T-306.mutant-tests.txt .agentsflower/tasks/.runtime/T-306.evidence/T-306.restored-green.txt
- V-91: pass - parent 787f042 exported to a temp tree and driven the same way: real build produced the roadmap page, real save silently stored zero roadmap files with no gap report (the original defect); the HEAD test file run on the parent produced 4 failures/errors across the new tests; evidence: .agentsflower/tasks/.runtime/T-306.evidence/T-306.parent-save.txt .agentsflower/tasks/.runtime/T-306.evidence/T-306.parent-newtests.txt
- V-92: pass - diff check clean; full suite 705 ran / 1 failed / 6 skipped, sole failure is test_git_init_dry_run_creates_nothing, reproduced identically on the parent commit and on the artifact (temp fixtures sit inside the user-profile git work tree on this host - confirmed: a git status inside %TEMP% resolved the C:\Users\Win10Pro repository); evidence: .agentsflower/tasks/.runtime/T-306.evidence/T-306.fullsuite.txt .agentsflower/tasks/.runtime/T-306.evidence/T-306.parent-envtest.txt .agentsflower/tasks/.runtime/T-306.evidence/T-306.head-envtest.txt
- V-93: pass - real entry point driven end-to-end: build -> `snapshot.py save` -> `snapshot.py list` -> `snapshot.py restore` -> rebuild inside restore; the fixed semantics reached observable output at each step; evidence: .agentsflower/tasks/.runtime/T-306.evidence/T-306.save.txt .agentsflower/tasks/.runtime/T-306.evidence/T-306.list.txt .agentsflower/tasks/.runtime/T-306.evidence/T-306.restore.txt
New defects (outside the task):
- dashboard/README.md line 36 still claims snapshot.py "does not cover the roadmap assets" - stale after this fix; the README was outside the checked task's Allowed files.
- dashboard/build.py line 7 docstring still points at the pre-rename `.agentflow/dashboard/snapshot.py` path; build.py was outside the checked task's Allowed files.
Cannot verify, needs:
- none - every criterion was driven with real inputs on the exact SHA and on the parent baseline.
Proposed memory updates:
- known-issues.md: test_git_init_dry_run_creates_nothing confirmed environmental once more (2026-11-12) - fails identically on parent 787f042 and on 7505559 because %TEMP% resolves inside the C:\Users\Win10Pro git work tree, so the --git-init dry run finds that repo's HEAD and plans no "git commit" action.
