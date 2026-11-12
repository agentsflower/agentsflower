# T-325: Verify git fixture isolation (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-303 @ eaf6b23e381f241e35570203cb47f971b288aa19
Independent check: none - independent verifier

## Goal

Independently verify T-303's artifact at the exact SHA `eaf6b23e381f241e35570203cb47f971b288aa19` in a fresh detached checkout and session. T-303 isolated test_install.py git fixtures from enclosing repositories via GIT_CEILING_DIRECTORIES - this host's %TEMP% sits inside the user-profile git worktree, which previously leaked a parent HEAD into installer probes and made the whole-suite check exit 1 for every task.

Procedure, fixed: (1) read the changed code and its caller surface at
this SHA; (2) drive the changed behavior with real inputs proving the
fixed semantics; (3) check error/edge paths are unchanged; (4) run the
Checks; (5) mutation check - temporarily break the fix and confirm the
new tests fail, restore, confirm green; (6) pre-fix baseline - drive the
same inputs on the parent commit and show the defect reproduced there;
(7) exercise the real caller chain end-to-end, not only unit seams.

## Acceptance criteria

- [ ] V-01: test_git_init_dry_run_creates_nothing passes on this host
  (temp inside the user-profile git worktree) AND in an isolated temp -
  hermetic both ways, reproduced not just claimed.
- [ ] V-02: Isolation is GIT_CEILING_DIRECTORIES to the fixture temp root
  via patch.dict in setUp with matched cleanup - no product change, no
  assertion change, no skip.
- [ ] V-03: Every class with git-dependent temp fixtures is isolated;
  classes that intentionally test nested-repo/workspace behavior still
  work (inner .git found before the ceiling).
- [ ] V-04: The whole suite is green on this checkout (0 failures).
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

- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"` -> pass (23 passed / 0 failed, Ran 23 tests in 52.470s, OK) - evidence: .agentsflower/tasks/.runtime/T-325.evidence/T-325.check-test_install.txt
- `git diff --check` -> pass (clean working tree, exit 0; `git diff --check bc68afd..eaf6b23` also clean) - evidence: .agentsflower/tasks/.runtime/T-325.evidence/T-325.diff-and-coverage.txt
Criteria:
- V-01: pass - on this host %TEMP% resolves to C:\Users\Win10Pro\AppData\Local\Temp and `git -C %TEMP% rev-parse --show-toplevel` returns C:/Users/Win10Pro with a valid HEAD (b43d5b7): the leak premise is real, and the full file is green 23/0 including test_git_init_dry_run_creates_nothing; the same file run with TEMP/TMP/TMPDIR pointed at E:\Temp\t325-iso (`git -C` rev-parse -> fatal, outside any repo) is green 23/0 again - evidence: .agentsflower/tasks/.runtime/T-325.evidence/T-325.check-test_install.txt, .agentsflower/tasks/.runtime/T-325.evidence/T-325.isolated-temp.txt
- V-02: pass - the commit adds exactly `"GIT_CEILING_DIRECTORIES": str(Path(self.tmp.name).resolve())` to the existing patch.dict(os.environ, {...AGENTFLOW_MACHINE_STATE_DIR...}) in both setUps; cleanup is the already-registered addCleanup(self.machine_env.stop); the whole commit is test_install.py +8/-2 - no product file, no assertion, no skip - evidence: .agentsflower/tasks/.runtime/T-325.evidence/T-325.diff-and-coverage.txt
- V-03: pass - the file has exactly three classes; TemporaryDirectory() exists only in InstallTests.setUp and WorkspaceInstallTests.setUp, both isolated identically; TemplateEntryPointTests has no temp/git fixture; intended inner-.git discovery still works inside the same green run: InstallTests.test_refusals (subfolder of the fixture repo -> inside-repo refusal) and WorkspaceInstallTests.test_install_and_update / test_refusals_explain_the_workspace_options (api/web child repos found before the ceiling) - evidence: .agentsflower/tasks/.runtime/T-325.evidence/T-325.diff-and-coverage.txt, .agentsflower/tasks/.runtime/T-325.evidence/T-325.check-test_install.txt
- V-04: pass - Ran 23 tests, OK, 0 failures on this checkout - evidence: .agentsflower/tasks/.runtime/T-325.evidence/T-325.check-test_install.txt
- V-90: pass - mutation renamed the env key to GIT_CEILING_DIRECTORIES_DISABLED in both setUps; `-k git_init` ran 4 tests: test_git_init_dry_run_creates_nothing FAILED (plan lacks the "git commit" action) while the 3 sibling git_init tests stayed green; `git checkout --` restored, the target test re-ran OK, `git status --porcelain` empty, HEAD still eaf6b23 - evidence: .agentsflower/tasks/.runtime/T-325.evidence/T-325.mutation-broken.txt, .agentsflower/tasks/.runtime/T-325.evidence/T-325.mutation-restored.txt
- V-91: pass - parent commit bc68afd extracted via `git archive` into %TEMP%\t325-prefix-base (itself inside C:/Users/Win10Pro per rev-parse); the same test FAILS there: AssertionError - the dry-run plan lists 'git init: ...\dry' plus add/create actions but no 'git commit'; on this artifact it passes identically - evidence: .agentsflower/tasks/.runtime/T-325.evidence/T-325.baseline-prefix.txt
- V-92: pass - `git diff --check` exit 0 on the clean worktree and across bc68afd..eaf6b23; the environmental test_git_init_dry_run_creates_nothing failure is reproduced identically on the unmodified parent extract (V-91), so it is pre-existing host temp leakage, not a defect of this artifact - evidence: .agentsflower/tasks/.runtime/T-325.evidence/T-325.diff-and-coverage.txt, .agentsflower/tasks/.runtime/T-325.evidence/T-325.baseline-prefix.txt
- V-93: pass - drove the real entry point `python .agentsflower/tools/install.py <plain> --git-init --dry-run` on a plain folder inside %TEMP%: without the ceiling the plan shows 'git init' and no 'git commit (initial AgentsFlower commit)' (127 actions); with GIT_CEILING_DIRECTORIES=<temp root> the identical command shows both 'git init' and 'git commit' (128 actions) - the fixture semantics reach the caller's observable output - evidence: .agentsflower/tasks/.runtime/T-325.evidence/T-325.caller-no-ceiling.txt, .agentsflower/tasks/.runtime/T-325.evidence/T-325.caller-with-ceiling.txt
New defects (outside the task):
- none
Cannot verify, needs:
- none
Proposed memory updates:
- none
