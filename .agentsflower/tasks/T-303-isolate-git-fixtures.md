# T-303: Isolate git fixtures from enclosing repos (env-unblock)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-303-isolate-git-fixtures
Worktree: E:/Projects/AgentFlow/worktrees/t-303-isolate-git-fixtures
Resume: none

## Goal

`test_install.py` git-dependent tests are not hermetic: fixtures run git
inside `tempfile.TemporaryDirectory()` but never stop git's parent-dir
discovery, so a temp dir that happens to sit inside an enclosing worktree
leaks that repo's state into installer probes. On this host `%TEMP%`
resolves under `C:\Users\Win10Pro`, which is itself a git worktree, so
`test_git_init_dry_run_creates_nothing` fails deterministically: the
`git -C <target> rev-parse --verify HEAD` probe in install.py finds the
user-profile repo's HEAD and the dry-run plan omits the expected
"git commit" action. The product behavior is correct (a target already
inside a repo must not get a nested initial commit); the TEST fixture is
what must isolate itself.

Make the fixture hermetic: patch `GIT_CEILING_DIRECTORIES` to the fixture's
temp root in the relevant `setUp`s (the same `patch.dict(os.environ, ...)`
pattern already used for `AGENTFLOW_MACHINE_STATE_DIR`), so every git
command the tests spawn stops parent-directory discovery at the temp
root and can never observe an enclosing repository. Apply it to every
test class in this file whose fixtures depend on git discovery inside the
temp dir (including `test_git_init_dry_run_creates_nothing` and any
siblings with the same leak shape), not only the currently failing one.
Do not change install.py or any product file, do not change assertions,
and do not skip or delete tests.

## Read first

- `.agentsflower/tests/test_install.py` (`setUp` methods, the
  `AGENTFLOW_MACHINE_STATE_DIR` patch.dict pattern, all git-dependent
  fixture classes)
- `.agentsflower/tools/install.py` around line 512 for the probe being
  isolated against (read-only, do not modify)

## Allowed files

- `.agentsflower/tests/test_install.py`

## Do not touch

- `.agentsflower/tools/install.py` or any other product file - the
  installer's parent-repo HEAD detection is correct product behavior.
- Assertions, test names, or test intent; no skips or deletions.
- Any file outside Allowed files.

## Acceptance criteria

- [ ] G-01: `test_git_init_dry_run_creates_nothing` passes on this host
  (where `%TEMP%` sits inside the `C:\Users\Win10Pro` git worktree) AND
  still passes with an isolated temp (hermetic both ways).
- [ ] G-02: Isolation uses `GIT_CEILING_DIRECTORIES` set to the fixture
  temp root via `patch.dict` in `setUp` with matching cleanup - not a
  product change, not an assertion change, not a skip.
- [ ] G-03: Every test class in this file whose fixture state depends on
  git parent discovery inside temp dirs gets the same isolation; classes
  that intentionally test nested-repo/workspace behavior keep working.
- [ ] G-04: The full test file passes with no new failures and no
  weakened or removed coverage.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: eaf6b23 on t-303-isolate-git-fixtures
Files:
- .agentsflower/tests/test_install.py - both temp-dir fixture setUps (InstallTests, WorkspaceInstallTests) now patch.dict GIT_CEILING_DIRECTORIES to the resolved temp root alongside AGENTFLOW_MACHINE_STATE_DIR, with the existing addCleanup stop
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"` -> pass (23 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> pass (700 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass (clean, no output)
Criteria:
- G-01: pass - test_git_init_dry_run_creates_nothing failed before the change on this host (enclosing C:\Users\Win10Pro repo HEAD found, "git commit" missing from the dry-run plan) and passes after it; the whole file also passes with TEMP/TMP pointed at a folder outside any repository
- G-02: pass - .agentsflower/tests/test_install.py adds GIT_CEILING_DIRECTORIES to the existing patch.dict(os.environ, ...) in setUp; cleanup comes from the already-registered addCleanup(self.machine_env.stop); no product, assertion, or skip changes
- G-03: pass - the same isolation went into both classes whose fixtures run git inside temp dirs (InstallTests, WorkspaceInstallTests); TemplateEntryPointTests has no temp/git fixture; nested-repo tests still pass because inner .git is found before the ceiling (test_refusals sub-folder, workspace api/web)
- G-04: pass - full suite 700 tests OK (skipped=6), no new failures
Found, not fixed:
- The suite is slow on this host (~14 min full run); the git LF->CRLF warnings in test output are harmless chatter from fixture commits, not a defect.
Proposed memory updates:
- none
