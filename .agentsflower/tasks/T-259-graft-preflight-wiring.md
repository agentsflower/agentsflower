# T-259: Graft wired into preflight (F12b)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-258
Independent check: tester
Branch: t-259-graft-preflight-wiring
Worktree: E:/Projects/AgentFlow/worktrees/t-259-graft-preflight-wiring
Resume: none

## Goal

`graft_blast_radius` in `gate.py` is dead code placed after `main()` - never reachable. Wire it into `preflight`'s open-task overlap loop (~line 450, where `overlap(a, b)` is already checked per open task `o`), concretely:

- Where the loop evaluates open task `o`, ALSO flag a problem when any of this task's allowed paths appears in `graft_blast_radius(o)` - the blast-radius set graft computes for `o`'s allowed files.
- The helper already returns [] on any exception (missing graft module, graph absent, MCP error) - keep that contract; in every failure mode preflight behaves exactly as today (literal overlap only). Never let the graft call crash or slow-fail preflight.
- Message shape: reuse the existing overlap message, noting the hit came via blast radius, so the refusal is diagnosable.
- If inspection proves `graft_blast_radius` cannot return a useful set for open tasks (e.g., it needs a graph that never exists on this host), remove the dead function instead and say which outcome was taken and why.

## Read first

- `.agentsflower/tools/gate.py` (`graft_blast_radius`, `preflight`, `main`)
- `.agentsflower/tests/test_done_gate.py`
- `.agentsflower/tests/test_graft.py`

## Allowed files

- `.agentsflower/tools/gate.py`
- `.agentsflower/tests/test_done_gate.py`
- `.agentsflower/tests/test_graft.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] G-01: `graft_blast_radius` is invoked from a live code path (prove the call chain) OR
  is removed as confirmed dead code with no intended consumer.
- [ ] G-02: If wired: missing/erroring graft degrades to a safe no-op, never crashes preflight.
- [ ] G-03: Preflight behavior for non-overlapping tasks unchanged.
- [ ] G-04: Regression coverage executes nonzero wiring cases.

## Checks

- `python -c "import re,subprocess,sys;r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True);err=r.stderr or '';bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err);ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad)<={'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing'});sys.exit(0 if ok else 1)"` (tolerates ONLY the two named known-bad tests; any other failure or >2 fails the check)
- `git diff --check`

## Result
Outcome: completed
Change: cbfda4b on t-259-graft-preflight-wiring
Files:
- .agentsflower/tools/gate.py - graft_blast_radius moved from after main() (dead code) into the preflight section, hardened (resolve_graft with auto_install=False so a launch gate never triggers `npm i -g`; the probe's own .runtime/graft cache dir is removed afterwards, same cleanup as studio.py), and called per open task in the overlap loop: this task's allowed paths overlapping the open task's blast-radius set are flagged via the existing overlap message with a "via blast radius" note
- .agentsflower/tests/test_done_gate.py - new GraftBlastRadiusTests (5 tests) driving gate.preflight in a disposable fixture repo, mocking only the graft CLI boundary
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (808 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- G-01: pass - wired, not removed. Call chain: gate.py preflight open-task loop calls graft_blast_radius(o) (lines 468-470), the helper (line 366) delegates to graft.graft_blast_radius(ROOT, o.allowed). Removal was rejected because the helper demonstrably returns a useful set: on a disposable repo probe it returned src/app.py + src/lib.py for target src/lib.py after `agentsflower graft build`. Live proof: `python .agentsflower/tools/gate.py preflight T-259` executed the path without error.
- G-02: pass - probe modes "noexe" (resolve_graft returns no binary) and "raise" (graft_impact raises) both yield problems == []; the blanket except keeps the [] contract and no install or wait can happen inside preflight
- G-03: pass - the literal overlap message is byte-identical ("(not merged yet)"), blast entries that literally overlap the open task's own allowed paths are filtered out so nothing is double-reported, and disjoint/unrelated cases yield problems == []
- G-04: pass - test_blast_radius_hit_is_flagged executes the real preflight -> gate.graft_blast_radius -> graft.graft_blast_radius chain against a nonzero blast set; only graft.graft_impact (the external CLI call) is mocked
Found, not fixed:
- graft's build cannot index dot-dirs ("dot-dirs are never overridable" in `graft build --help`), so .agentsflower/ paths - which is where this template repo's own tasks point their Allowed files - never appear in a blast radius and the new check is inert for the template's own dogfooding; it fires in installed projects whose tasks name ordinary source paths. A graft CLI limitation, outside this task's scope.
- Ambient ledger state: a real `gate.py preflight T-259` also reports literal Allowed-files overlap with the open task T-275 - pre-existing scheduling state, unrelated to this change.
- Each blast-radius probe costs one `graft callers` subprocess per allowed path of each open task (bounded by run_graft_cmd timeout=120); fast no-op when no graph exists, but a repo with a warm graph and many open tasks pays that per preflight - acceptable today, worth watching.
Proposed memory updates:
- none
