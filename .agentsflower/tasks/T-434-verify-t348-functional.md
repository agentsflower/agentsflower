# T-434: Verify platform-probe singleflight (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-348
Independent check: none
Branch: t-434-verify-t348-functional
Worktree: E:/Projects/AgentFlow/worktrees/t-434-verify-t348-functional
Resume: none
Verifies: T-348 @ 12563fa49ddbf667100f10d092d30be6c342a1b4

## Goal

Independently verify T-348 artifact 12563fa49ddbf667100f10d092d30be6c342a1b4: same-key concurrent probes now run
singleflight (one probe, followers get the completed entry) while different keys never
block each other and no probe runs under the lock. Build your own concurrency fixture in
a checkout of 12563fa49ddbf667100f10d092d30be6c342a1b4: hold a probe stub blocked, send concurrent same-key callers, count
probe invocations; then hold key A blocked and confirm key B's probe completes;
then confirm every _platform_probe_cache access in studio.py still sits inside
_capacity_probe_lock. Do not just re-run the developer tests.

## Read first

- `.agentsflower/tasks/T-348-platform-probe-cache-safety.md` (contract under test, Result at 12563fa49ddbf667100f10d092d30be6c342a1b4)
- `.agentsflower/tools/studio.py` (_platform_probe_cache singleflight, ~2970-3050)
- `.agentsflower/tests/test_studio.py` (TestCapacityHub concurrent tests)

## Allowed files

- `.agentsflower/tasks/.runtime/T-434.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of 12563fa49ddbf667100f10d092d30be6c342a1b4)

## Acceptance criteria

- V-01: [functional] your own fixture shows exactly one probe for N concurrent same-key callers, and followers receive the completed entry
- V-02: [functional] different keys do not block: a probe for key B completes while key A's probe is held
- V-03: [functional] failure path: a failing leader does not strand followers (marker cleared or replaced; followers fall back) - drive a stub that raises
- V-04: [functional] no probe runs under the lock and every cache access holds it - verify against the code at 12563fa49ddbf667100f10d092d30be6c342a1b4; suite passes; record counts

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (179 passed / 0 failed, 126s, exit 0; run in the detached 12563fa checkout)
Criteria:
- V-01: pass - own fixture held the probe stub blocked while 4 more same-key callers arrived: exactly 1 probe invocation while parked and overall; all 5 callers returned the leader's payload as distinct deepcopies (cached=False); the pending marker was replaced by {at,data} and a later caller was served cached=True. Also asserted dynamically that the stub observed _capacity_probe_lock.locked()==False (no probe under the lock). evidence: .agentsflower/tasks/.runtime/T-434.evidence/T-434.singleflight.txt, .agentsflower/tasks/.runtime/T-434.evidence/T-434.fixture_singleflight.py
- V-02: pass - key t434a probe held on a threading.Event; a concurrent t434b probe completed in 0.000s on the main thread while t434a was still blocked, then t434a completed after release. Markers are per key; the lock is only held for short cache reads/writes. evidence: .agentsflower/tasks/.runtime/T-434.evidence/T-434.singleflight.txt
- V-03: pass - stub that raises on first call: leader got RuntimeError, its marker was deleted (mid-flight entry had only {event}; final entry has {at,data}, no event key); both parked followers completed - the first ran the fallback probe (calls=2 total) and stored the entry, the second was served that completed entry. No thread stranded (all joined). evidence: .agentsflower/tasks/.runtime/T-434.evidence/T-434.singleflight.txt
- V-04: pass - AST audit of studio.py at 12563fa: 10 `with _capacity_probe_lock` blocks; 13 _platform_probe_cache references = 1 module-level init + 12 runtime accesses, all 12 inside the lock (0 outside); 34 probe/state call sites, 0 under the lock (incl. _PLATFORM_PROBES[key](flow_root) at studio.py:2986 and _probe_provider at :3030). Suite 179/179 OK. evidence: .agentsflower/tasks/.runtime/T-434.evidence/T-434.lock_audit.txt, .agentsflower/tasks/.runtime/T-434.evidence/T-434.lock_audit.py, .agentsflower/tasks/.runtime/T-434.evidence/T-434.check_test_studio.txt
New defects (outside the task):
- none
Cannot verify, needs:
- nothing
Proposed memory updates:
- none
