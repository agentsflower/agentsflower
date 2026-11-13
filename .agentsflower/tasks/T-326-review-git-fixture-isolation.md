# T-326: Review git fixture isolation (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-303 @ eaf6b23e381f241e35570203cb47f971b288aa19
Independent check: none - independent reviewer

## Goal

Independent code review of T-303's artifact at the exact SHA `eaf6b23e381f241e35570203cb47f971b288aa19` in a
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

- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"` -> pass (23 passed / 0 failed, evidence: .agentsflower/tasks/.runtime/T-326.evidence/T-326.unittest-test_install-default-temp.txt)
- `git diff --check` -> pass (clean, no output; also clean on `git diff --check eaf6b23^ eaf6b23`, evidence: .agentsflower/tasks/.runtime/T-326.evidence/T-326.git-diff-check.txt)
Criteria:
- R-01: pass - `git show eaf6b23 --stat` changes exactly one file, `.agentsflower/tests/test_install.py` (+8/-2), the sole Allowed file; review worktree is detached at the Verifies SHA and clean - evidence: .agentsflower/tasks/.runtime/T-326.evidence/T-326.t303_commit.diff, .agentsflower/tasks/.runtime/T-326.evidence/T-326.worktree-status.txt
- R-02: pass - the diff edits only the two `setUp` `patch.dict(os.environ, ...)` bodies (InstallTests, WorkspaceInstallTests); no assertion, test name, skip or deletion touched; `test_git_init_dry_run_creates_nothing` asserts real behavior (plan.actions contains "git init" and "git commit", `.git` not created); 23/23 pass both on this host's leaking TEMP and with TEMP pointed outside any repo - evidence: .agentsflower/tasks/.runtime/T-326.evidence/T-326.t303_commit.diff, .agentsflower/tasks/.runtime/T-326.evidence/T-326.unittest-test_install-default-temp.txt, .agentsflower/tasks/.runtime/T-326.evidence/T-326.unittest-test_install-isolated-temp.txt
- R-03: pass - install.py:512 probes `git -C <target> rev-parse --verify HEAD`; without isolation `%TEMP%` resolves inside the C:/Users/Win10Pro worktree (HEAD b43d5b7 visible, the stated leak is real here); with GIT_CEILING_DIRECTORIES=<resolved temp root> a git call under the temp root reports `not a git repository`, so the probe correctly sees no enclosing repo; fixture repos under the temp root still find their own `.git` first (workspace api/web nested assertions preserved). Verified boundary: a git call with cwd equal to the ceiling dir itself is not bounded (git never excludes the cwd); no fixture invokes git at the temp root, only at subdirectories - evidence: .agentsflower/tasks/.runtime/T-326.evidence/T-326.ceiling-mechanism.txt
- R-04: pass - no error-path, refusal or SystemExit changes; refusal assertions unchanged and passing; the `git()` return-code contract and all failure shapes are identical (install.py untouched) - evidence: .agentsflower/tasks/.runtime/T-326.evidence/T-326.t303_commit.diff
- R-05: pass - the only additions are two identical `GIT_CEILING_DIRECTORIES` entries on the pre-existing patch.dict; no prints, no commented-out logic, no unrelated edits, no new network or destructive calls; env restore via the existing `addCleanup(self.machine_env.stop)` prevents cross-test leakage - evidence: .agentsflower/tasks/.runtime/T-326.evidence/T-326.t303_commit.diff
New defects (outside the task):
- none
Cannot verify, needs:
- none
Proposed memory updates:
- none
