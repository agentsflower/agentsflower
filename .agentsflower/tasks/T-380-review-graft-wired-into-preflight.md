# T-T-380: Review graft wired into preflight (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-259 @ cbfda4b57013e346770044dd93379c7a7af733d5
Independent check: none - independent reviewer

## Goal

Review-only verification of T-259's artifact at the exact SHA
`cbfda4b57013e346770044dd93379c7a7af733d5` in a fresh detached
checkout and session. Do not modify anything.

Read `git show cbfda4b57013e346770044dd93379c7a7af733d5` and
judge:

- Placement: the preflight call site is inside the open-task
  overlap loop and the former dead-code call is gone;
  graft_blast_radius still returns its set shape.
- Safety: resolve_graft(auto_install=False) - no `npm i -g` can
  fire inside a launch gate; blanket except preserves the []
  contract; .runtime/graft probe cache is removed afterwards.
- Message: overlap reporting reuses the literal message and
  filters self-overlaps; "via blast radius" is appended, not a
  new message class.
- Tests: GraftBlastRadiusTests mock only the external CLI
  (graft_impact); the five cases cover hit-flagging and both
  degradation modes with nonzero assertions.
- Scope: gate.py + test_done_gate.py only.
- Honesty: every Result claim matches the code, incl. the
  dot-dir inertness disclosure.
## Acceptance criteria

- [ ] R-01: Call site moved into preflight; dead code removed.
- [ ] R-02: auto_install=False and cleanup proven in code; no
  install path reachable.
- [ ] R-03: Overlap message reuse + blast note as described.
- [ ] R-04: Tests mock only the CLI boundary and assert real
  flagging.
- [ ] R-05: Diff scope is the two allowed files; no Result claim
  contradicts the code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (clean at cbfda4b; worktree is detached HEAD == Verifies SHA, tree unmodified: evidence .agentsflower/tasks/.runtime/T-380.evidence/worktree-status.txt, git-diff-check.txt)
Criteria:
- R-01: pass - checked: gate.py:366 defines graft_blast_radius inside the preflight section; gate.py:468-470 invokes it inside the `for oid in open_ids:` overlap loop; the file ends at `sys.exit(main())` so the dead post-main copy is gone; graft.py:213 graft_blast_radius still returns a sorted list, the set shape is preserved (evidence .agentsflower/tasks/.runtime/T-380.evidence/T-259-cbfda4b.diff)
- R-02: pass - checked: gate.py:370 gates on graft.resolve_graft(auto_install=False); graft.py:55-56 returns (None, err) before the `npm i -g` branch (graft.py:67-84), so no install can fire; the inner run_graft_cmd resolve runs only after the outer check proved an exe via PATH/APPDATA and re-finds it in the same pre-install steps; probe-cache cleanup had_rt + finally shutil.rmtree (gate.py:372-379) mirrors studio.py:604-616; blanket `except Exception: return []` keeps the [] contract
- R-03: pass - checked: literal message gate.py:467 is byte-unchanged; blast message gate.py:469-470 reuses the same template with " via blast radius" appended before " (not merged yet)", not a new message class; the filter at gate.py:468 drops blast entries overlapping the open task's own allowed paths - self-overlaps such as the symbol's own path graft echoes in matches - preventing double-report with the literal check
- R-04: pass - checked: `python -m unittest test_done_gate.GraftBlastRadiusTests -v` -> 5/5 ok at cbfda4b (.agentsflower/tasks/.runtime/T-380.evidence/test-runs.txt); the probe runs the real gate.preflight -> gate.graft_blast_radius -> graft.graft_blast_radius chain in a disposable fixture repo; only graft.resolve_graft (binary locator) and graft.graft_impact (`graft callers` subprocess) are patched - the external CLI boundary; the hit case asserts the exact flagged message, noexe/raise assert [], unrelated and literal-message regressions are covered
- R-05: pass - checked: `git show cbfda4b --stat` touches only .agentsflower/tools/gate.py and .agentsflower/tests/test_done_gate.py, both inside T-259 Allowed files (test_graft.py was allowed, not required); cited lines 366 and 468-470 match the file; the studio.py cleanup claim verified at studio.py:604-616; the dot-dir inertness disclosure is present in the T-259 Result "Found, not fixed" and corroborated by .agentsflower/state/known-issues.md (2026-11-14 T-259 entry). Minor imprecision, not a contradiction: the G-04 line says "only graft.graft_impact ... is mocked" while the probe also patches graft.resolve_graft - same external CLI boundary, no internals of the gate module mocked
New defects (outside the task):
- test_run_task.RunTaskTests.test_resume_sha_keeps_drafts_bad_sha_refuses_and_start_fresh_resets failed once during a full-suite run in this worktree (808 tests, 1 failure, 6 skipped; evidence .agentsflower/tasks/.runtime/T-380.evidence/full-suite-tail.txt): the managed-processes liveness check refused on stray pid 10200 before the ancestor check ran. The test passes in an isolated re-run (evidence test-runs.txt) - a flaky process-liveness/test-isolation issue in run_task, unrelated to this diff
Cannot verify, needs:
- The T-259 Result's probe anecdote (graft returned src/app.py + src/lib.py for target src/lib.py on a disposable repo) is a historical experiment claim not reproducible verbatim here; the code path it describes exists and behaves as claimed
Proposed memory updates:
- none
