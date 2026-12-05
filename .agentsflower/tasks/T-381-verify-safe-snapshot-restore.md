# T-T-381: Verify safe snapshot restore (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-270 @ ac9176dc97fa8d8e79f69dcabbcd23d68d8b0cdc
Independent check: none - independent verifier

## Goal

Independently verify T-270's artifact at the exact SHA
`ac9176dc97fa8d8e79f69dcabbcd23d68d8b0cdc` in a fresh detached
checkout and session. T-270 made dashboard/snapshot.py
`restore()` atomic: it refuses a version with no restorable
sources or a truncated/non-file asset BEFORE any live write,
stages the complete set under `.restore-*`, backs up live
sources and built pages, and on a mid-restore or post-apply
build error restores the complete old state via os.replace.

Procedure, fixed: (1) read the diff and Result; (2) run
test_dashboard.py - 4 new SnapshotTests must pass and every
T-269 test unchanged-green; (3) independently reproduce a
corrupt-snapshot refusal (empty version and a zero-byte asset):
no live file, no before-restore version touched; (4) inject a
write error on a mid-apply file and a build error after the
swap: every live source and built page must be back at complete
previous content including files the apply had created;
(5) confirm skip-missing notes still print per absent file.
## Acceptance criteria

- [ ] V-01: Corrupt/truncated snapshots are refused before any
  live change (both variants demonstrated independently).
- [ ] V-02: Mid-apply write error AND post-apply build error
  each roll back to the complete old state.
- [ ] V-03: Valid restore + skip-missing behavior (T-269)
  unchanged.
- [ ] V-04: The 4 new tests execute real refusal/rollback cases;
  test_dashboard.py green.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_dashboard.py"` -> pass (54 ran / 0 failed / 0 skipped, at ac9176dc detached)
- `git diff --check` -> pass (exit 0 on the clean detached checkout; `git diff --check ac9176dc^ ac9176dc` on the artifact commit itself also clean)
Criteria:
- V-01: pass - independently reproduced with a disposable fixture driving the real restore() at ac9176dc (not the developer's tests): an empty version holding only NOTE.txt, a version with a zero-byte common.css and a version where common.css is a directory each exit nonzero with "is corrupt, restore refused" BEFORE save("before-restore") runs - all 10 live sources and 3 built pages byte-identical afterwards, no v*-before-restore created, no .restore-* left behind. evidence: .agentsflower/tasks/.runtime/T-381.evidence/T-381.repro.py, .agentsflower/tasks/.runtime/T-381.evidence/T-381.repro.log
- V-02: pass - both rollback paths demonstrated with real injection. (a) OSError injected on the 3rd write into the live dashboard (proven mid-apply by a destination counter, writes were build.py/template.html/graph_template.html): every live source and built page returned to complete previous content AND template.html - deleted beforehand, so the apply had created it - was removed again by the rollback. (b) a fake build wrote a broken index.html then raised CalledProcessError after the full swap: sources and all built pages (including the mangled index.html) rolled back to previous content; "restore failed, kept the previous state" printed; before-restore backup preserved the live state. evidence: .agentsflower/tasks/.runtime/T-381.evidence/T-381.repro.py, .agentsflower/tasks/.runtime/T-381.evidence/T-381.repro.log
- V-03: pass - a real valid restore of a pre-roadmap version ran end to end against the unmocked code path (restored files carry the version content, the restored stub build.py ran via a real subprocess, "restored from v1-pre-roadmap" printed); each of the 3 absent roadmap files produced its own "left unchanged:" note and kept its live content; the before-restore snapshot holds the live state. The T-269 snapshot tests are unchanged in the diff and green in the suite. evidence: .agentsflower/tasks/.runtime/T-381.evidence/T-381.repro.log, .agentsflower/tasks/.runtime/T-381.evidence/T-381.checks.log
- V-04: pass - the 4 new SnapshotTests exercise real refusal/rollback cases against the production code path: assertRaises(SystemExit) with full live-state comparison on two corrupt variants, an OSError injected in staging, a counted mid-apply OSError (asserts len(applied)==3) and a patched CalledProcessError build failure - each asserting the complete old state and no .restore-* residue. test_dashboard.py is green at the artifact SHA: 54 tests, OK. evidence: .agentsflower/tasks/.runtime/T-381.evidence/T-381.checks.log
New defects (outside the task):
- none observed
Cannot verify, needs:
- nothing; all criteria exercised on this host against the detached ac9176dc checkout
Proposed memory updates:
- none
