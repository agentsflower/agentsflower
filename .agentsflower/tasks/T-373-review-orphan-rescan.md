# T-373: Review watchdog orphan rescan (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-368 @ f4964f43748a65644d70f7d02954c4d22d625168
Independent check: none - independent reviewer

## Goal

Review-only verification of T-368's artifact at the exact SHA
`f4964f43748a65644d70f7d02954c4d22d625168` in a fresh detached
checkout and session. Do not modify anything - review the change
for correctness, safety and honesty.

Read `git show f4964f43748a65644d70f7d02954c4d22d625168` and
judge mechanically:

- Correctness: the union ppid map (pre-kill table + rescan
  enumeration) is built once; the upward walk is depth-bounded
  and cycle-safe; reaching root or a recorded member pid marks
  the candidate correctly.
- Safety: candidates enter the same identity gate as the T-351
  rescan - no kill without confirmed pid_start postdating the
  recorded bound; leftover surfacing preserved; POSIX branch
  untouched; KILL_TIMEOUT respected; no unbounded waits.
- Coverage: the new test uses real processes and reproduces the
  dead-never-recorded-intermediate shape; it fails on the
  pre-change code.
- Honesty: the disclosed boundary (intermediate dead before
  kill_tree entry => unreachable, literal mini_repro still
  ESCAPED) is stated in the Result and matches the mechanism;
  no claim overstates coverage.
- Scope: only run_task.py + test_worker_watchdog.py.

## Acceptance criteria

- [ ] R-01: Union ppid walk correctly reaches dead-mid orphans;
  bounded and cycle-safe.
- [ ] R-02: Identity gate, kill bound, leftover merge, POSIX
  branch and job handling unchanged in behavior.
- [ ] R-03: The regression test is real and fails pre-change.
- [ ] R-04: The disclosed remaining boundary is accurate and not
  understated; no Result claim contradicts the code.
- [ ] R-05: Diff scope is the two allowed files.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (clean on the detached worktree; also clean as `git diff --check 6217076..f4964f4`)
Criteria:
- R-01: pass - reviewed code at f4964f4 run_task.py:858-915: `pre_table` is captured once at entry, `live = _proc_table()` once post-settle, `parents` union map built once; each live process walks upward `for _ in range(32)` with a `seen` set (depth-bounded, cycle-safe), and `anc in anchors` marks it where anchors = {root: worker_start} + recorded members; dead-mid reach proven empirically - .agentsflower/tasks/.runtime/T-373.evidence/T-373.new-test-at-sha.log (OK) vs .agentsflower/tasks/.runtime/T-373.evidence/T-373.new-test-pre-change.log (FAIL, orphan survived at parent 6217076)
- R-02: pass - union strays enter the same `strays` dict and extras loop; kill only when `pid_start` measurable AND >= the recorded-anchor bound, else appended to extras and merged by `write_managed(pid, (tree or [])+extras)` so leftover_processes surfaces them (mocked stray test's None/50-not-killed-and-surfaced + 250-killed assertions intact, only the `_proc_table` read index bumped 2->3 for the new pre-kill read - a pure read, no behavior change); all 22 added run_task.py lines sit inside `os.name == "nt"` before its return, POSIX branch untouched; `_job_terminate(pid)` still best-effort ahead of the rescan; every taskkill keeps `env_seconds("AGENTFLOW_KILL_TIMEOUT", KILL_TIMEOUT)`; the walk itself is dict lookups, no waits; watchdog file 21/21 OK - .agentsflower/tasks/.runtime/T-373.evidence/T-373.watchdog-file-at-sha.log
- R-03: pass - the test uses real processes (w/mid/g are real Popen trees; only `managed_tree` is patched, the documented never-recorded seam of mini_repro) and runs real `_proc_table`/taskkill; verified to FAIL on pre-change code by running it in a temp mirror (parent-SHA tools/ + f4964f4 tests/): "an orphan under a dead never-recorded intermediate survived kill_tree" - .agentsflower/tasks/.runtime/T-373.evidence/T-373.new-test-pre-change.log; passes at f4964f4 - .agentsflower/tasks/.runtime/T-373.evidence/T-373.new-test-at-sha.log
- R-04: pass - ran a temp copy of .agentsflower/tasks/.runtime/T-350.evidence/mini_repro.py importing run_task from this exact checkout: `RESULT: ESCAPED - G survived kill_tree` - .agentsflower/tasks/.runtime/T-373.evidence/mini-repro-at-sha.log; the mechanism matches the disclosure (a mid dead before kill_tree entry is in neither pre_table nor live, so `parents.get(mid)` is None and the chain breaks before any anchor); the Result states the boundary in W-01 and "Found, not fixed", claims only the post-entry coverage the code delivers, and the job-backstop host-dependence note is accurate (no job is assigned in the repro; `_job_active` returned None on this host)
- R-05: pass - `git show --stat f4964f4`: only .agentsflower/tools/run_task.py (+22) and .agentsflower/tests/test_worker_watchdog.py (+54/-2)
New defects (outside the task):
- none in the artifact; process note: sibling tester task T-372's Task File still has an empty Result although its runtime records exist - the verification it planned is fully covered here
Cannot verify, needs:
- nothing
Proposed memory updates:
- none needed; known-issues.md already records the sharpened boundary (2026-11-13 entry matches what this review reproduced)
