# T-432: Verify studio read-safety fix (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-344
Independent check: none
Branch: t-432-verify-t344-functional
Worktree: E:/Projects/AgentFlow/worktrees/t-432-verify-t344-functional
Resume: none
Verifies: T-344 @ d87efe0f276b6007f0358d1dc4cfabd4be5724a7

## Goal

Independently verify T-344 artifact d87efe0f276b6007f0358d1dc4cfabd4be5724a7. Recipe: in a clean checkout of d87efe0f276b6007f0358d1dc4cfabd4be5724a7,
(1) run `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` and record counts;
(2) write a standalone python script in your evidence dir that imports studio, seeds
_capacity_probe_cache with a payload object, mutates the object the way the handler does
(data["default_model"] = "x"), then deep-copy-reads the cache under _capacity_probe_lock and
asserts the stored snapshot is untorn (no mid-update field); optionally run a ThreadingHTTPServer
variant where one request mutates while a concurrent GET reads the cached body;
(3) confirm the artifact's store site uses copy.deepcopy before caching.

## Read first

- `.agentsflower/tasks/T-344-studio-http-read-safety.md` (contract under test, Result at d87efe0f276b6007f0358d1dc4cfabd4be5724a7)
- `.agentsflower/tools/studio.py` (probe_capacity, _capacity_probe_cache, _capacity_probe_lock)
- `.agentsflower/tests/test_studio.py` (TestCapacityHub)

## Allowed files

- `.agentsflower/tasks/.runtime/T-432.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of d87efe0f276b6007f0358d1dc4cfabd4be5724a7)

## Acceptance criteria

- V-01: [functional] your own fixture reproduces the torn-read scenario and shows the artifact is immune: a cached read during payload mutation returns a complete consistent snapshot (negative control optional but valuable: pre-fix code tears)
- V-02: [functional] no serialization regression: concurrent requests to probe/other endpoints are still served concurrently; endpoints still return correct payloads
- V-03: [functional] the audit enumeration is honest: spot-check that no other handler-reachable module-level mutable is mutated without the lock (verify the Result inventory against the code)
- V-04: [functional] suite passes at d87efe0f276b6007f0358d1dc4cfabd4be5724a7; record pass/fail counts

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (174 passed / 0 failed, 122.2s) at d87efe0f276b6007f0358d1dc4cfabd4be5724a7 (detached HEAD, clean worktree). evidence: .agentsflower/tasks/.runtime/T-432.evidence/T-432.check1_test_studio.txt
Criteria:
- V-01: pass - independent tester fixture reproduces the torn-read scenario and the artifact is immune: (a) 4 reader threads deep-copy-read `_capacity_probe_cache` under `_capacity_probe_lock` through 200 mutation cycles on the returned payload (`default_model`, `mid_update`, platform append, nested `local_free.installed` append) - zero tears, and `_capacity_probe_cache["data"] is not resp`; (b) real ThreadingHTTPServer run: a `?refresh=1` GET held mid-mutation inside send_json while a concurrent GET was served `cached: true` with a complete snapshot and no mutation markers; (c) negative control - re-seeding the cache pre-fix style (same object, no deepcopy) makes this same fixture observe the tear, so the check discriminates. evidence: .agentsflower/tasks/.runtime/T-432.evidence/T-432.torn_read_fixture.py and .agentsflower/tasks/.runtime/T-432.evidence/T-432.fixture_output.txt
- V-02: pass - no serialization regression: with the refresh request still blocked mid-response, the concurrent `/api/capacity/probe` GET answered in 0.01s and `/api/failover/status` in 0.02s; both bodies correct (`ok`, `chain`, complete `platforms`/`local_free`), and the refresh response itself was complete with its own `default_model`/`mid_update` annotations intact. evidence: .agentsflower/tasks/.runtime/T-432.evidence/T-432.fixture_output.txt
- V-03: pass - the Result's audit enumeration is honest. Independent sweep found exactly the five module-level mutables named (`_capacity_probe_cache`, `_platform_probe_cache`, `GENERIC_PROJECT_DIR_NAMES`, `SUGGESTED_LOCAL_MODELS`, `_PLATFORM_PROBES`); every cache access (studio.py:2967-2973, 2986-3004, 3043-3046, 3110-3113) sits inside `with _capacity_probe_lock:`, the `at`/`data`/`scope` triple updates under one `with`; the three collections are only read; no `global` statements, no `StudioHandler` class attributes, no `self.server.*` writes. The documented residual (`data["local_free"]["suggested"]` aliasing `SUGGESTED_LOCAL_MODELS`, studio.py:3105) is real but unreachable by mutation - no handler mutates the nested list.
- V-04: pass - suite at d87efe0f276b6007f0358d1dc4cfabd4be5724a7: Ran 174 tests, OK, 0 failures. evidence: .agentsflower/tasks/.runtime/T-432.evidence/T-432.check1_test_studio.txt
Store site confirmed: studio.py:3112 `_capacity_probe_cache["data"] = copy.deepcopy(data)` inside `_capacity_probe_lock`; read path studio.py:3043-3050 returns `copy.deepcopy(cached)`.
New defects (outside the task):
- none
Cannot verify, needs:
- none
Proposed memory updates:
- none
