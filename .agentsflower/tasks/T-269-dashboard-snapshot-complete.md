# T-269: Complete dashboard snapshot (F17a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-269-dashboard-snapshot-complete
Worktree: E:/Projects/AgentFlow/worktrees/t-269-dashboard-snapshot-complete
Resume: 7505559086ab6b38f52fefabdabd9a866157a25f

## Goal

`.agentsflower/dashboard/snapshot.py` produces a dashboard snapshot that
can omit parts of the live dashboard: the snapshot must cover the index,
the graph view, and the roadmap view, with consistent templates, CSS and
JS - a snapshot that renders the index but drops graph/roadmap assets (or
ships mismatched template/asset versions) is incomplete. Verify what the
snapshot currently captures versus what the live dashboard serves, close
the gap, and make consistency checkable (same template/asset set across
all three views, no dangling references).

## Read first

- `.agentsflower/dashboard/snapshot.py`
- `.agentsflower/dashboard/` (template.html, graph_template.html,
  roadmap_template.html, shared css/js) to enumerate what live views need
- `.agentsflower/tests/test_dashboard.py` for snapshot fixtures

## Allowed files

- `.agentsflower/dashboard/snapshot.py`
- `.agentsflower/tests/test_dashboard.py`

## Do not touch

- `dashboard/build.py` (T-268 spans it), other dashboard assets unless the
  snapshot consistency fix requires it, other tools, state files, remotes,
  pushes, deployment.

## Acceptance criteria

- [ ] D-01: A generated snapshot contains working index, graph and roadmap
  views - every asset each view references is present in the snapshot.
- [ ] D-02: Template/CSS/JS versions are consistent across the three
  captured views (no view rendered against a different asset set).
- [ ] D-03: A snapshot produced when one view's source is missing reports
  that gap explicitly rather than silently shipping a partial snapshot.
- [ ] D-04: Regression coverage executes nonzero cases: full three-view
  snapshot completeness, asset consistency, explicit gap report.
- [ ] D-05: Regression coverage exercises restore() itself, including
  the skip-missing branch (a version lacking roadmap files restores
  current sources unchanged with per-file notes) - the review found the
  committed tests never call restore().
- [ ] D-06: The `.agentflow/dashboard/...` usage lines inside
  snapshot.py resolve to `.agentsflower/` (stale path in a touched
  file).

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"`
- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err); ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad) <= {'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing'}); sys.exit(0 if ok else 1)"`  # full suite; tolerates only the two documented pre-existing defects (watchdog flake, git_init dry-run plan)
- `git diff --check`

## Result
Outcome: completed
Change: 7505559 on t-269-dashboard-snapshot-complete
Files:
- .agentsflower/dashboard/snapshot.py - SOURCES/PAGES cover the roadmap view (roadmap_template.html, roadmap.css, roadmap.js, out/roadmap.html) alongside index/graph; save() reports missing sources/pages on stdout and records them in the version's NOTE.txt; restore() skips files absent from an older version with an explicit "left unchanged" line instead of crashing on pre-roadmap versions; docstring usage/versions paths updated from .agentflow/ to .agentsflower/
- .agentsflower/tests/test_dashboard.py - SnapshotTests: full three-view completeness, per-view asset-set consistency derived from the live templates' /*MARKER*/ references, explicit gap report on a missing source and page, restore() coverage incl. the skip-missing branch, and a usage-path regression check
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"` -> pass (50 passed / 0 failed)
- `python -c "import re,subprocess,sys; ..."` -> pass (exit 0; full suite tolerates only the two documented pre-existing defects - watchdog flake, git_init dry-run plan)
- `git diff --check` -> pass
Criteria:
- D-01: pass - SOURCES covers all three view templates plus every asset they inline and build.py; PAGES covers index.html, graph.html, roadmap.html; verified by SnapshotTests.test_snapshot_covers_every_view_source_and_page - .agentsflower/dashboard/snapshot.py
- D-02: pass - SnapshotTests.test_snapshot_set_matches_what_each_live_view_renders derives each live template's referenced assets from its /*MARKER*/ placeholders and asserts every one is in SOURCES, so a view rendered against a missing/mismatched asset set fails the check; one save() copies one consistent set into one version dir
- D-03: pass - save() prints "missing from snapshot: <files>" and appends "missing: ..." to the version's NOTE.txt instead of silently shipping a partial snapshot; covered by SnapshotTests.test_missing_source_and_page_are_reported (missing roadmap_template.html and out/roadmap.html both reported)
- D-04: pass - SnapshotTests adds nonzero cases (three-view completeness, live-view asset consistency, explicit gap report, restore() incl. skip-missing, usage paths), all executed by the targeted check above
- D-05: pass - SnapshotTests.test_restore_replays_version_and_notes_every_skipped_file calls snapshot.restore("v1") on a pre-roadmap version lacking roadmap_template.html/roadmap.css/roadmap.js: exactly one "left unchanged: <file>" note per missing file, those files keep their current content, present files are restored from the version, and save("before-restore") captured the current sources first
- D-06: pass - all .agentflow/dashboard/ usage and versions paths in the snapshot.py docstring now read .agentsflower/dashboard/; guarded by SnapshotTests.test_usage_lines_point_at_agentsflower
Found, not fixed:
- Attempt 4 note: no code changes were needed - the resumed commit 7505559 (attempt 2) already satisfies every criterion; this attempt re-ran all Checks and rewrote the Result. Verify runs 1-3 passed on this SHA; verify 4 failed only on "Task File changed above ## Result since the attempt started" (header edit race), not on the work
- test_install.py::test_git_init_dry_run_creates_nothing is a documented tolerated failure (pre-existing/environmental, outside Allowed files); on this host %TEMP% resolves inside the C:/Users/Win10Pro git repo, so the dry-run's `git rev-parse --verify HEAD` sees that repo's HEAD and plans no commit; same failure T-267 and earlier T-269 attempts reported
- AGENTS.md project rule asks for a CHANGELOG.md entry, VERSION bump and decisions.md entry on dashboard changes; those files are outside this task's Allowed files (snapshot.py + test_dashboard.py only) - left to the Orchestrator
Proposed memory updates:
- known-issues.md: test_install.py::test_git_init_dry_run_creates_nothing failing on main is environmental - on hosts where %TEMP% (or the test cwd) sits inside a parent git repo, install.py's --git-init dry-run `rev-parse --verify HEAD` finds the parent repo HEAD and omits the planned "git commit" action (already proposed by T-267 and earlier T-269 attempts; root cause confirmed again)
- known-issues.md: the full-suite unittest run can flake once beyond the two tolerated defects (observed 2026-11-14 by attempt 3: first wrapper execution exited 1, immediate rerun showed only test_git_init_dry_run_creates_nothing); rerun before treating as a new failure
