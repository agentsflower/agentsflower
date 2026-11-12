# T-309: Review migration preserve partial (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-237 @ b489378d97f8a19699965fe9d69990409f2e0f9e
Independent check: none - independent reviewer

## Goal

Independent code review of T-237's artifact at the exact SHA `b489378d97f8a19699965fe9d69990409f2e0f9e` in a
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
- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"` -> fail (25 passed / 1 failed) under default %TEMP%: test_git_init_dry_run_creates_nothing. Environmental, verified independently: %TEMP% sits inside git repository C:\Users\Win10Pro (HEAD b43d5b7), so the disposable temp project resolves an ambient HEAD and no "git commit" is planned; the failing path (git-init dry run) is untouched by this diff. Same command with TEMP/TMP=C:\Temp\af-t309 (outside any git tree) -> pass (26 passed / 0 failed). Matches the checked task's "Found, not fixed" note.
- `git diff --check` -> pass; `git diff --check b489378^ b489378` -> clean
Criteria:
- R-01: pass - `git show b489378 --stat`: only .agentsflower/tools/install.py and .agentsflower/tests/test_install.py changed; both in the task's Allowed list
- R-02: pass - - test diff is purely additive (+84/-0); three new tests call install.install for real and assert exact file contents, leftover contents and absence/presence of paths - evidence: .agentsflower/tasks/.runtime/T-309.evidence
- R-03: pass - MERGE_PROTECTED=("state","tasks") routes dir-vs-dir conflicts to _merge_protected; _prefer_legacy implements exactly the pinned stub-or-smaller heuristic; non-conflicting moves, type-clash and canonical-win paths preserved; clean migration still wholesale-renames (install.py ~455-481, ~285-314)
- R-04: pass - same failure shapes as before: OSError-guarded rmdir + .agentflow-migrated-leftover[-N] fallback unchanged, rename/stat failures propagate as OSError exactly as pre-change renames did; losers are parked by rename, nothing deleted
- R-05: pass - no unrelated edits, imports, debug prints or commented-out code in the diff; added comments explain intent only; no new network or destructive calls
New defects (outside the task):
- none in the artifact. Observation: the recursive dir-vs-dir branch and a `tasks/` dir conflict are not exercised by the new tests (fixtures conflict only under state/); coverage still satisfies M-01/M-02/M-03.
Cannot verify, needs:
- nothing
Proposed memory updates:
- known-issues.md: endorse the checked task's proposal - tests assuming a repo-free %TEMP% (test_git_init_dry_run_creates_nothing) fail on this machine because C:\Users\Win10Pro is a git repository; rerun with TEMP/TMP outside it (verified: 26/26 pass).
