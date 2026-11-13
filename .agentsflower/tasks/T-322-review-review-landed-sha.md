# T-322: Review review landed SHA (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-275 @ 9751465ec3763a29af035ec148b5986bc605ae9b
Independent check: none - independent reviewer

## Goal

Independent code review of T-275's artifact at the exact SHA `9751465ec3763a29af035ec148b5986bc605ae9b` in a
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

- `python -m unittest discover -s .agentsflower/tests -p "test_gate.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_gate.py"` -> fail (0 ran / 0 collected, exit 5 'NO TESTS RAN' - .agentsflower/tests/test_gate.py does not exist at 9751465 or anywhere in git history; evidence: .agentsflower/tasks/.runtime/T-322.evidence/T-322.2.check1.txt)
- `git diff --check` -> pass (exit 0, no output; detached HEAD 9751465, clean worktree; supplementary `git diff --check 263ae19..9751465` on the reviewed diff also clean; evidence: .agentsflower/tasks/.runtime/T-322.evidence/T-322.2.check2.txt)
Criteria:
- R-01: pass - `git show --name-status 9751465` lists exactly two modified files: .agentsflower/tools/gate.py (+64/-3) and .agentsflower/tests/test_done_gate.py (+101/-0), both inside T-275's Allowed files; .agentsflower/tools/accept.py was allowed but untouched, as the Result claims; evidence: .agentsflower/tasks/.runtime/T-322.evidence/T-322.2.diff_stat.txt
- R-02: pass - test diff is +101/-0: nothing deleted or weakened; new CarrierRefTests (6 tests) executes real `gate.py verify` runs against real disposable git fixtures and asserts exit codes and message text ('merge resolution differs from the verified artifact', 'outside the verified change set', 'Independent check: tester', 'not done') - real behavior, not shapes; covers V-01 (equivalent carrier passes), V-02 (divergent resolution and outside-set changes fail), V-03 (plain reason with a mutated carrier still passes), V-04 (reference not done fails), plus the developer-Change reference variant; at this SHA test_done_gate.py runs 32/32 OK and test_accept.py 10/10 OK; evidence: .agentsflower/tasks/.runtime/T-322.evidence/T-322.2.supp_test_done_gate.txt, .agentsflower/tasks/.runtime/T-322.evidence/T-322.2.supp_test_accept.txt
- R-03: pass - verified against gate.py, not assumed: per reference, covered = `git diff --name-only main...<refSha>` (the artifact's own change set; the merge-base is stable as main advances) and differs = `git diff --name-only <refSha>..<branchSha>`; every carrier-changed path (main...branch, the same set the Allowed-files gate computes) must sit in at least one done reference's covered set and must not differ from every covering reference - for a single reference this is exactly the pinned rule (covered AND content-identical); referenced artifact = a tester's Verifies commits with Verdict 'pass' only, or a developer's Result Change, matching the pin; absent, not-done or unparseable references fail naming 'needs a fresh independent check (Independent check: tester)'; adjacent paths preserved: the `ind` dispatch order (tester -> none -> error) is identical to the old `elif not ind.startswith("none")`, and changed_by is populated only under `if not bad` so it is never read partially. Sharp edge, disclosed in T-275's Result and fail-closed: `re.findall(r"T-\d+", ind)` makes EVERY T-NNN token in a `none - <reason>` a carrier claim, so an incidental mention (existing T-094 cites rejected T-093 narratively) would now demand that task be done plus coverage - a defensible reading of 'references another task id', but future `none` reasons must avoid incidental T-NNN tokens.
- R-04: pass - new failures append to the same `bad` problem list with the pinned 'needs a fresh independent check (Independent check: tester)' phrasing; verify/done control flow, exit codes and record shapes untouched; a failing `git()` yields empty covered/differs sets, which flags paths rather than crashing (fail-closed); the tester branch and the invalid-`ind` error string are unchanged.
- R-05: pass - the 64 added lines are two pure read-only helpers (referenced_artifact, none_ref_problems) plus a 3-line dispatch restructure; no prints, breakpoints, commented-out logic or new imports (`re` already imported); git usage is diff/rev-parse only - no network or destructive calls; the commit touches nothing outside the two files.
New defects (outside the task):
- T-322's own `## Checks` contract names the nonexistent .agentsflower/tests/test_gate.py, so the verbatim check collects 0 tests and exits 5 - as written it proves nothing (gate.py's coverage lives in test_done_gate.py and test_accept.py). The identical sibling contract T-313 has the same defect. Mechanically harmless here because gate.py verify/done run `## Checks` only for developer tasks, but the contract check is vacuous and should be corrected (e.g. test_done_gate.py) in future review-task contracts.
- Pre-existing, unrelated, re-confirmed: the full suite fails one test on this host - test_install.InstallTests.test_git_init_dry_run_creates_nothing (attempt-1 evidence: .agentsflower/tasks/.runtime/T-322.evidence/T-322.supp_full_suite.txt, 706 ran / 1 failed) - because %TEMP% sits inside the C:/Users/Win10Pro git work tree; install.py and test_install.py are untouched by this diff (name-status evidence), so the failure cannot be introduced by it.
Cannot verify, needs:
- nothing - the review completed at the pinned SHA; both contract checks ran verbatim, focused supplements ran fresh, and the 706-test full suite output comes from attempt 1's run at this same SHA in this same clean worktree (evidence cited) rather than a re-run.
Proposed memory updates:
- none (worker role writes no Canonical Memory)