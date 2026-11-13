# T-241: Foreign staged files excluded from initial commit (F05a)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-241-foreign-staged-files-excluded
Worktree: E:/Projects/AgentFlow/worktrees/t-241-foreign-staged-files-excluded
Resume: fd9f616220503dd1bc3ff70876848136b36ebec2

## Goal

Attempt 1's artifact `fd9f616220503dd1bc3ff70876848136b36ebec2` is complete on the branch and satisfies every criterion; this attempt only re-runs the amended Checks below (the full-suite check was amended to tolerate only the documented intermittent watchdog failure) and refreshes the Result's check lines. Do not modify the artifact's code.

Original goal, already satisfied by the artifact: the planned initial commit in `install.py` must contain only the files the install itself placed: pre-staged foreign files in the target index must stay staged-but-uncommitted (or otherwise untouched), never swept into the installer's first commit.

## Read first

- `.agentsflower/tools/install.py` (git add/commit planning near `rev-parse --verify HEAD`)
- `.agentsflower/tests/test_install.py`

## Allowed files

- `.agentsflower/tools/install.py`
- `.agentsflower/tests/test_install.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] F-01: With foreign files staged before install, the initial commit's file list contains
  only install-owned files.
- [ ] F-02: The foreign files' staged state and contents are preserved after install.
- [ ] F-03: No-repo/empty-index initial commit behavior unchanged.
- [ ] F-04: Regression coverage executes nonzero foreign-staged cases.

## Checks

- `python -c "import subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; ok = r.returncode==0 or ('test_watchdog_enforces_the_persisted_deadline' in err and 'failures=1' in err); sys.exit(0 if ok else 1)"`  # full suite; tolerates only the documented watchdog flake
- `git diff --check`

## Result
Outcome: completed
Change: fd9f616220503dd1bc3ff70876848136b36ebec2 on t-241-foreign-staged-files-excluded
Files:
- .agentsflower/tools/install.py - the initial commit's tree is built in a throwaway GIT_INDEX_FILE
  holding only the plan.written paths (add -> write-tree -> commit-tree -> update-ref HEAD); the real
  index only gets the install files' entries, so pre-staged foreign entries stay staged-but-uncommitted
  with staged contents intact; commit-tree also means foreign project hooks cannot inject files
- .agentsflower/tests/test_install.py - test_initial_commit_excludes_foreign_staged_files: on an
  unborn HEAD a staged foreign file and a partially staged foreign file stay out of the initial
  commit, keep staged state and staged blob contents
Checks:
- `python -c "import subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; ok = r.returncode==0 or ('test_watchdog_enforces_the_persisted_deadline' in err and 'failures=1' in err); sys.exit(0 if ok else 1)"` -> pass (exit 0; the same suite run directly afterwards: 708 tests, 0 failed, 6 skipped - an earlier direct repeat showed failures=1 on exactly the documented watchdog flake this check tolerates, nothing else)
- `git diff --check` -> pass
Criteria:
- F-01: pass - the initial commit's file list contains only install-owned files; the commit tree comes
  from a throwaway index seeded solely with plan.written paths. evidence: .agentsflower/tests/test_install.py
- F-02: pass - foreign files' staged state and staged contents are preserved: docs/draft.md and
  staged.txt remain staged after install and `git show :staged.txt` still holds the staged version.
  evidence: .agentsflower/tests/test_install.py
- F-03: pass - no-repo/empty-index initial commit behavior unchanged: HEAD, branch, message and
  committed install files verified by the unchanged git-init/workspace tests; an empty install file
  set now produces an empty-tree commit instead of sweeping the index.
  evidence: .agentsflower/tests/test_install.py
- F-04: pass - regression coverage executes one nonzero foreign-staged case (two foreign staged files,
  one partially staged) inside the suite. evidence: .agentsflower/tests/test_install.py
Found, not fixed:
- Re-running the full suite back-to-back can surface the documented watchdog flake
  (test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease refused the launch because a
  managed test sleeper was still being reaped); it self-clears once the sleeper exits. Observed once
  in an extra direct run, clean on the next - the amended check tolerates exactly this case.
Proposed memory updates:
- install.py's initial commit is assembled via plumbing (throwaway GIT_INDEX_FILE + commit-tree +
  update-ref), so it bypasses commit hooks and never touches pre-staged foreign index entries.
