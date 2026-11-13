# T-372: Verify watchdog orphan rescan (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-368 @ f4964f43748a65644d70f7d02954c4d22d625168
Independent check: none - independent verifier

## Goal

Independently verify T-368's artifact at the exact SHA
`f4964f43748a65644d70f7d02954c4d22d625168` in a fresh detached
checkout and session. T-368 extended `kill_tree`'s Windows
post-kill rescan: capture the pre-kill `_proc_table()` at entry,
then after the recorded-anchor rescan build a union child->ppid
map (pre-kill table + one rescan enumeration) and walk each live
process's ppid chain upward (bounded, cycle-safe); a chain
reaching the root or a recorded member pid makes the process a
candidate under the unchanged identity gate/kill bound/leftover
merge. It added the real-process regression test
`test_kill_tree_rescan_reaches_an_orphan_under_a_dead_unrecorded_mid`.

Procedure, fixed: (1) read the diff; (2) run the watchdog test
file; (3) run the new regression test alone and confirm it kills
the orphan (it must fail on the pre-change code - verify by
stash or by reading the mechanism); (4) re-run
`.agentsflower/tasks/.runtime/T-350.evidence/mini_repro.py` at
this SHA and record what it prints (ESCAPED is the disclosed
boundary - confirm it, do not claim closure); (5) verify the
identity gate: candidates with unconfirmed/stale pid_start are
never killed; (6) confirm POSIX branch untouched and the rescan
is bounded (one enumeration + fixed settle, KILL_TIMEOUT).

## Acceptance criteria

- [ ] V-01: Orphan-under-dead-unrecorded-intermediate is found
  via the union ppid walk and killed when pid_start confirms;
  regression test fails pre-change, passes after.
- [ ] V-02: Unconfirmed/stale/reused candidates never killed;
  they surface via leftover reporting.
- [ ] V-03: Rescan bounded (one enumeration + fixed settle,
  KILL_TIMEOUT); POSIX unchanged; job handling best-effort.
- [ ] V-04: The disclosed boundary reproduced honestly:
  mini_repro's dead-before-entry intermediate still escapes -
  recorded in the Result, not claimed fixed.
- [ ] V-05: Full watchdog file passes at this SHA.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_worker_watchdog.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_worker_watchdog.py"` -> pass (21 passed / 0 failed, 21.9s, at f4964f4 detached)
- `git diff --check` -> pass (exit 0, clean detached checkout)
Criteria:
- V-01: pass - the new test was run against a scratch `git archive` copy of the parent SHA 6217076 (current test file overlaid, no git state touched): it fails with "an orphan under a dead never-recorded intermediate survived kill_tree"; at f4964f4 it passes. Code read confirms the mechanism: `pre_table = _proc_table()` at nt-branch entry holds mid->W while mid still lives; after the anchor rescan, `live` + union `parents` map walks G->mid->W (32-hop, `seen` cycle-safe) into `strays`; the unchanged extras gate kills G since pid_start(G) >= worker_start. evidence: .agentsflower/tasks/.runtime/T-372.evidence/T-372.prechange-test-fails.txt, .agentsflower/tasks/.runtime/T-372.evidence/T-372.postchange-test-passes.txt
- V-02: pass - pass-2 candidates enter the same `strays`/`extras` pipeline: `s is None or bound is None or s < bound` skips the kill; every candidate is appended to `extras` and merged via `write_managed`, so `leftover_processes`/`read_managed` surfaces unconfirmed strays. The mocked `test_kill_tree_rescan_never_kills_an_unconfirmed_stray` (read index bumped 2->3, matching the new pre-kill `_proc_table()` read: reads 1-3 snap, 4+ post) still asserts (None,False), (50,False), (250,True) and passes in the 21/21 run.
- V-03: pass - the addition is exactly one `_proc_table()` enumeration plus per-process upward walks capped at 32 dict-lookup hops; the single 0.5s settle is the pre-existing T-351 one; every taskkill stays under `env_seconds("AGENTFLOW_KILL_TIMEOUT", KILL_TIMEOUT)`; all added lines sit inside `os.name == "nt"` before its return (POSIX tail is context only); `_job_terminate` still runs best-effort ahead of the rescan.
- V-04: pass - ran `.agentsflower/tasks/.runtime/T-350.evidence/mini_repro.py` at f4964f4: managed_tree=[], job_active=None, RESULT: ESCAPED - G survived kill_tree. Boundary confirmed, not closed: a mid dead before kill_tree entry is absent from `pre_table`, so no recorded linkage exists for the walk. evidence: .agentsflower/tasks/.runtime/T-372.evidence/T-372.mini-repro.txt
- V-05: pass - full watchdog file: 21/21 at f4964f4. evidence: .agentsflower/tasks/.runtime/T-372.evidence/T-372.watchdog-file.txt
New defects (outside the task):
- none observed
Cannot verify, needs:
- nothing; all criteria checked on this host (Windows, no working job backstop - matching the test's documented host dependence)
Proposed memory updates:
- none beyond what T-368's own Result already proposed (its known-issues wording is accurate: the union walk covers intermediates alive at kill_tree entry; dead-before-entry still escapes)
