# T-433: Review studio read-safety fix (review tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-344
Independent check: none
Branch: t-433-review-t344
Worktree: E:/Projects/AgentFlow/worktrees/t-433-review-t344
Resume: none
Verifies: T-344 @ d87efe0f276b6007f0358d1dc4cfabd4be5724a7

## Goal

Independently review T-344 artifact d87efe0f276b6007f0358d1dc4cfabd4be5724a7: confirm the fix is minimal and correct for
torn-read safety (deepcopy-on-store, no new locks, no write serialization), that the
contract scope was respected (read consistency only; write atomicity is T-264 scope),
and that the two new tests would fail on the pre-fix code. Read the diff and the
relevant code yourself.

## Read first

- `.agentsflower/tasks/T-344-studio-http-read-safety.md` (contract under test, Result at d87efe0f276b6007f0358d1dc4cfabd4be5724a7)
- `.agentsflower/tools/studio.py` (probe_capacity, _capacity_probe_cache, _capacity_probe_lock)
- `.agentsflower/tests/test_studio.py` (TestCapacityHub)

## Allowed files

- `.agentsflower/tasks/.runtime/T-433.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of d87efe0f276b6007f0358d1dc4cfabd4be5724a7)

## Acceptance criteria

- R-01: [review] the studio.py hunk in `git show d87efe0f276b6007f0358d1dc4cfabd4be5724a7` is only the deepcopy-on-store in probe_capacity; nothing else in studio.py changed
- R-02: [review] no new locks and no write-path serialization added; handler endpoints and response payloads untouched
- R-03: [review] each new TestCapacityHub test names a pre-fix failure mode (cite the assertion that would fail on the parent revision)
- R-04: [review] the Result's module-mutable inventory matches `grep -n '^_[A-Za-z_][A-Za-z0-9_]* = ' studio.py` output at d87efe0f276b6007f0358d1dc4cfabd4be5724a7; no files beyond the two Allowed files changed

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (174 passed / 0 failed, 118.7s; run in the disposable checkout whose HEAD is d87efe0f276b6007f0358d1dc4cfabd4be5724a7) evidence: .agentsflower/tasks/.runtime/T-433.evidence/T-433.check1_test_studio.txt
Criteria:
- R-01: pass - `git show d87efe0` changes studio.py in exactly one hunk: `- _capacity_probe_cache["data"] = data` / `+ _capacity_probe_cache["data"] = copy.deepcopy(data)` at studio.py:3112, inside `probe_capacity` under the pre-existing `with _capacity_probe_lock:`; nothing else in studio.py changed (stat: 1 insertion / 1 deletion). evidence: .agentsflower/tasks/.runtime/T-433.evidence/T-433.diff-d87efe0.txt
- R-02: pass - the diff adds no lock, semaphore or write-path serialization; the store stays inside the pre-existing `_capacity_probe_lock` (studio.py:2696) and `probe_capacity` still returns the same `data` object it always returned, so the `/api/capacity/probe` handler (studio.py:4295-4309, still annotating `data["default_model"]` at :4308) and every other endpoint/payload are untouched; `copy` was already imported (studio.py:12) and the deepcopy-on-store matches the existing `_platform_probe_cache` convention (:2973, :3004). evidence: .agentsflower/tasks/.runtime/T-433.evidence/T-433.diff-d87efe0.txt
- R-03: pass - both new tests fail on the parent revision (verified by running them against `git show d87efe0^:studio.py` in the disposable checkout, then restoring; worktree left clean): `test_probe_payload_mutation_does_not_tear_shared_cache` fails at `self.assertNotIn("default_model", second)` (test_studio.py:2027 - the handler-style post-return mutation of the returned payload rewrites the shared cached snapshot), and `test_concurrent_get_never_sees_mid_update_cache_entry` fails at `self.assertNotIn("mid_update", second)` (test_studio.py:2077 - a concurrent cached GET is served the object still being mutated by the in-flight refresh). Each docstring names its pre-fix failure mode; both pass post-fix in the full-suite run. evidence: .agentsflower/tasks/.runtime/T-433.evidence/T-433.prefix_two_tests.txt
- R-04: pass - `grep -n '^_[A-Za-z_][A-Za-z0-9_]* = ' studio.py` at d87efe0 lists 12 names; the Result enumerates both mutable caches (`_capacity_probe_cache` :2694, `_platform_probe_cache` :2695) and `_PLATFORM_PROBES` (:2941, dict - verified no mutation sites), plus the non-underscore mutables `GENERIC_PROJECT_DIR_NAMES` (set:98, read-only at :113) and `SUGGESTED_LOCAL_MODELS` (list:2698, aliased into payloads at :3105, verified never mutated); the remaining grep hits are 5 compiled regexes (:2749,:2750,:2796,:3567,:3568,:3571), 2 tuples (:3157,:3158) and `_capacity_probe_lock` (:2696) - the only hit not literally inside the Result's "immutable (regexes, tuples, Paths, scalars)" catch-all, but it is the guard the contract itself pinned, not unaccounted shared data; `grep '\bglobal\b'` finds no statements, matching the Result's claim; `git show --stat` confirms only the two Allowed files changed. evidence: .agentsflower/tasks/.runtime/T-433.evidence/T-433.module_mutables_grep.txt
New defects (outside the task):
- none
Cannot verify, needs:
- nothing - every check ran locally in the disposable checkout
Proposed memory updates:
- none
