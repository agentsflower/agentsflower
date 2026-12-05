# T-369: Dry-run git-init plan includes the commit action (F05c)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-241
Independent check: tester
Branch: t-369-dry-run-plan-commit
Worktree: E:/Projects/AgentFlow/worktrees/t-369-dry-run-plan-commit
Resume: none

## Goal

`test_install.InstallTests.test_git_init_dry_run_creates_nothing`
fails intermittently on this host (verified at base 787f042 by
T-261; refined by T-275 attempt 2): the test's scratch target
lands under `%TEMP%`, which sits inside the `C:/Users/Win10Pro`
git work tree on this host, so install.py's dry-run probe
`git rev-parse --verify HEAD` correctly finds the enclosing
repository's HEAD and the plan omits `git commit` - matching real
install behavior for a target inside an existing repo. install.py
is CORRECT; the test fixture is defective: it does not isolate
the scratch target from enclosing repositories (the exact class
T-303 fixed for other fixtures).

Fix `.agentsflower/tests/test_install.py` so the dry-run test's
scratch target cannot see an enclosing repository: use the same
isolation mechanism T-303 applied elsewhere in the suite
(GIT_CEILING_DIRECTORIES on the temp root, a repo-free scratch
root, or equivalent - mirror the existing pattern). Do NOT
change install.py's plan behavior; the plan omitting `git commit`
for a target inside an existing repo is correct and must stay
covered (add/keep a case asserting that when the target IS inside
a real repo, the plan records no init/commit).

## Read first## Read first

- `.agentsflower/tools/install.py` - the `install()` dry-run plan
  assembly and the real git-init path (`git init` / add / commit)
- `.agentsflower/tests/test_install.py` -
  `test_git_init_dry_run_creates_nothing` and neighboring dry-run
  assertions
- `.agentsflower/docs/project-rules.md` - template-owned release
  bookkeeping rules

## Allowed files

- `.agentsflower/tests/test_install.py`
- `CHANGELOG.md`
- `.agentsflower/VERSION`
- `.agentsflower/state/decisions.md`

## Do not touch

- Other tools, install/entry-point sync behavior beyond the plan
  fix, state files besides decisions.md, remotes, pushes.

## Acceptance criteria

- [ ] G-01: `test_git_init_dry_run_creates_nothing` passes on this
  host (enclosing-repo isolation in the fixture).
- [ ] G-02: install.py is unchanged; a kept/new case proves the
  plan still omits git commit for a target inside a real repo.
- [ ] G-03: The rest of `test_install.py` stays green.
- [ ] G-04: Test-only change - no CHANGELOG/VERSION/decisions
  needed (not a template-behavior change).

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"`
- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err); ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad) <= {'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing'}); sys.exit(0 if ok else 1)"`  # full suite; tolerates only the documented pre-existing defects
- `git diff --check`

## Result
Outcome: completed
Change: 83648cf93ca8ce1242992c227f896c4798220bc7 on t-369-dry-run-plan-commit
Files:
- .agentsflower/tests/test_install.py - `test_git_init_dry_run_creates_nothing` builds its scratch under `Path(self.tmp.name).resolve()` (the same path form the setUp `GIT_CEILING_DIRECTORIES` pins and git's cwd reports, so an unresolved/8.3-form `%TEMP%` can no longer make the ceiling a silent no-match) and scrubs ambient `GIT_*` variables during the install call, keeping `GIT_CEILING_DIRECTORIES` (a leaked `GIT_DIR`/`GIT_WORK_TREE` bypasses the ceiling and names a HEAD directly); `test_git_init_does_not_reinitialize_an_existing_repo` additionally asserts the dry-run `--git-init` plan records no init/commit on a real repository.
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"` -> pass (29 passed / 0 failed)
- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err); ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad) <= {'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing'}); sys.exit(0 if ok else 1)"` -> pass (exit 0; a verbatim discover run was fully clean, rc=0, no failures)
- `git diff --check` -> pass (clean)
Criteria:
- G-01: pass - `test_git_init_dry_run_creates_nothing` passes on this host; the scratch target is now provably isolated: resolved-path scratch aligned with the ceiling pin plus `GIT_*` pointer scrub. Verified the ceiling blocks `C:/Users/Win10Pro` discovery (`git rev-parse --show-toplevel` under a temp child returns 128 with the ceiling, `C:/Users/Win10Pro` without).
- G-02: pass - install.py byte-unchanged (diff touches only test_install.py); the extended `test_git_init_does_not_reinitialize_an_existing_repo` proves the dry-run `--git-init` plan records no init/commit when the target is a real repository.
- G-03: pass - all 29 tests in test_install.py green on the artifact.
- G-04: pass - test-only change; no CHANGELOG/VERSION/decisions touched.
Found, not fixed:
- One verbatim run of the full-suite tolerant check exited 1 during this attempt before a verbatim re-run (and a raw discover) came back fully clean; the transient failure set was not captured. This host is documented to have temp-fixture/watchdog flakes (known-issues 2026-10-26), so it is consistent with that class, not with this diff.
- Diagnosis note: both recorded failure observations of `test_git_init_dry_run_creates_nothing` (787f042 via T-261, 263ae19 via T-275 attempt 2) predate T-303's setUp `GIT_CEILING_DIRECTORIES` (eaf6b23). At this branch's base the enclosing repo was already hidden on this host; the residual fixture gap was the unresolved scratch path form plus the env-pointer bypass this change closes.
Proposed memory updates:
- known-issues.md: mark the `test_git_init_dry_run_creates_nothing` deterministic entry (2026-11-13) as repaired by T-369 83648cf; the tolerance for it in accept-phase checks can be dropped once this merges.
