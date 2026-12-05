# T-270: Safe snapshot restore (F17b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-269
Independent check: tester
Branch: t-270-safe-snapshot-restore
Worktree: E:/Projects/AgentFlow/worktrees/t-270-safe-snapshot-restore
Resume: none

## Goal

`dashboard/snapshot.py`'s `restore()` must refuse a corrupt/incomplete snapshot BEFORE touching the live dashboard: validate the full asset set first; a mid-restore error must leave either the complete old state or the complete new state - never a mixed version.

## Read first

- `.agentsflower/dashboard/snapshot.py` (`restore`, manifest/asset checks from T-269)
- `.agentsflower/tests/test_dashboard.py` (T-269 snapshot tests)

## Allowed files

- `.agentsflower/dashboard/snapshot.py`
- `.agentsflower/tests/test_dashboard.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] R-01: Corrupt/truncated snapshot restores refuse before any live file is replaced.
- [ ] R-02: An error injected mid-restore leaves old-or-new-complete state (prove via injection).
- [ ] R-03: Valid snapshot restore + skip-missing behavior (T-269) unchanged.
- [ ] R-04: Regression coverage executes nonzero corrupt/error cases.

## Checks

- `python -c "import re,subprocess,sys;r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True);err=r.stderr or '';bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err);ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad)<={'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing'});sys.exit(0 if ok else 1)"` (tolerates ONLY the two named known-bad tests; any other failure or >2 fails the check)
- `git diff --check`

## Result
Outcome: completed
Change: ac9176d on t-270-safe-snapshot-restore
Files:
- .agentsflower/dashboard/snapshot.py - restore() refuses a version with no restorable sources or a truncated/non-file asset before any live write; stages the complete set in `.restore-*` under HERE, backs up live sources and built pages, and on a mid-restore error puts the complete old state back via os.replace (incl. files the apply had created); docstring notes the refusal/rollback contract
- .agentsflower/tests/test_dashboard.py - 4 new SnapshotTests: corrupt refusal before any live change, staging read error, mid-apply write error, post-apply build error; `import shutil` added
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (807 ran, 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- R-01: pass - test_corrupt_snapshot_is_refused_before_any_live_change: empty version and zero-byte asset both exit nonzero before any live file or before-restore version is touched
- R-02: pass - test_write_error_mid_apply_rolls_back_to_complete_old_state (error on the 3rd replaced file) and test_build_error_after_apply_rolls_back_to_complete_old_state (build fails after full swap): every live source and built page verified back at complete previous content
- R-03: pass - test_restore_replays_version_and_notes_every_skipped_file and all T-269 tests pass unchanged; skip-missing notes still print per absent file
- R-04: pass - nonzero corrupt (2 refused variants) and injected read/write/build error cases execute in the 4 new tests
Found, not fixed:
- Task File originally named `.agentsflower/tools/dashboard/snapshot.py` in "Read first"/"Allowed files"; the file lives at `.agentsflower/dashboard/snapshot.py` - contract path typo, corrected in the Task File after attempt 1
Proposed memory updates:
- none
