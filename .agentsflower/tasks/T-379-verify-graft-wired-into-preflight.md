# T-T-379: Verify graft wired into preflight (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-259 @ cbfda4b57013e346770044dd93379c7a7af733d5
Independent check: none - independent verifier

## Goal

Independently verify T-259's artifact at the exact SHA
`cbfda4b57013e346770044dd93379c7a7af733d5` in a fresh detached
checkout and session. T-259 moved `graft_blast_radius` from dead
code after gate.py's main() into the preflight open-task overlap
loop: an open task's allowed paths overlapping THIS task's
allowed paths via the graft blast radius are flagged with a
"via blast radius" note; resolve_graft is called with
auto_install=False and the probe's .runtime/graft cache dir is
cleaned afterwards.

Procedure, fixed: (1) read the diff and Result; (2) run
test_done_gate.py - 5 new GraftBlastRadiusTests must pass;
(3) execute the real chain: `python .agentsflower/tools/gate.py
preflight T-259` exercises the path without error; (4) prove the
helper is useful: on a disposable fixture repo with a built
graft graph, `graft callers` on an allowed path returns a
nonzero blast set and an open task whose allowed paths overlap
that set IS flagged via the existing overlap message;
(5) prove degradation: no-graft-binary and graft-raises cases
yield problems == [] and never trigger an install.
## Acceptance criteria

- [ ] V-01: gate.py preflight calls graft_blast_radius per open
  task in the overlap loop (the dead-code call after main() is
  gone).
- [ ] V-02: A real nonzero blast-radius overlap is flagged via
  the existing overlap message with the "via blast radius"
  note; self-overlapping entries are filtered.
- [ ] V-03: No-binary and raising-graft probes degrade to []
  with no install attempted (auto_install=False proven).
- [ ] V-04: 5 new GraftBlastRadiusTests execute the real
  preflight->helper->graft.graft_blast_radius chain; only the
  graft CLI boundary is mocked; test_done_gate.py green.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_done_gate.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_done_gate.py"` -> pass (37 passed / 0 failed)
- `git diff --check` -> pass
Criteria:
- V-01: pass - graft_blast_radius (gate.py:366) is invoked per open task at gate.py:468 inside the preflight overlap loop; the dead copy after main() is gone (file ends at sys.exit(main())); real `python .agentsflower/tools/gate.py preflight T-259` in the detached cbfda4b checkout ran the open-task loop without error (exit 1 only on the known ambient literal overlap with open T-275) and left no .runtime/graft residue; evidence: .agentsflower/tasks/.runtime/T-379.evidence/T-379.preflight_t259.txt
- V-02: pass - disposable fixture repo (git init, src/old.py defines helper(), src/new.py calls it, src/far.py unrelated) with a real `graft build` graph (6 nodes, 5 edges): real `graft callers src/old.py` returned hit src/new.py, graft.graft_blast_radius returned ['src/new.py', 'src/old.py'], and real `gate.py preflight T-001 --live T-002` flagged exactly "Allowed files 'src/new.py' overlaps T-002 'src/new.py' via blast radius (not merged yet)"; the blast set's own src/old.py entry (literal self-overlap with T-002 allowed) was filtered out; control with allowed=src/far.py yielded []; evidence: .agentsflower/tasks/.runtime/T-379.evidence/T-379.fixture_real_chain.txt
- V-03: pass - probe modes noexe (resolve -> (None, missing)) and raise (graft_impact raises) both yield problems == []; a recording spy proves the gate-level resolve call uses auto_install=False, and real graft.resolve_graft(auto_install=False) with graft and npm both absent from PATH/APPDATA returns "(auto-install disabled)" without ever reaching npm - no install can run inside preflight; evidence: .agentsflower/tasks/.runtime/T-379.evidence/T-379.blast_probe_modes.txt .agentsflower/tasks/.runtime/T-379.evidence/T-379.resolve_no_install.txt
- V-04: pass - the 5 GraftBlastRadiusTests (test_blast_radius_hit_is_flagged, test_erroring_graft_degrades_to_literal_only, test_literal_overlap_message_is_unchanged, test_missing_graft_degrades_to_literal_only, test_unrelated_blast_radius_flags_nothing) drive the real gate.preflight -> gate.graft_blast_radius -> graft.graft_blast_radius chain in a disposable fixture; only graft.resolve_graft (binary lookup) and graft.graft_impact (the external CLI subprocess) are patched - the blast-set parsing is real; test_done_gate.py is green; evidence: .agentsflower/tasks/.runtime/T-379.evidence/T-379.checks_unittest.txt
New defects (outside the task):
- none. Observation, not a defect: run_graft_cmd re-resolves the binary with its own default auto_install=True, but that call is reachable only after the gate-level auto_install=False guard already found the executable - the no-binary path returns [] before any subprocess; this is pre-existing graft.py signature behavior, unchanged by T-259.
Cannot verify, needs:
- nothing
Proposed memory updates:
- none
