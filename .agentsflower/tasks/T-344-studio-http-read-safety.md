# T-344: Studio HTTP read safety under concurrency (F14a, decomposed)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-343
Independent check: tester
Branch: t-344-studio-read-safety
Worktree: E:/Projects/AgentFlow/worktrees/t-344-studio-read-safety
Resume: d87efe0

## Goal

Leaf of T-263 (Jev Hard 1.80 -> decomposed: T-343 + T-344). After
T-343 makes the Studio server concurrent, requests can observe shared
mutable state mid-update.

This leaf: audit `StudioHandler`'s handler-reachable module-level
mutable state and add the minimal synchronization needed so a GET
observing shared state during a concurrent request never sees a
half-updated object (no torn reads). Do NOT serialize all writes -
F14b's dedicated task T-264 owns write atomicity; this leaf only makes
reads consistent under the new concurrent server. Keep endpoint
semantics, payloads and response content unchanged.

Pinned inventory (verify exhaustively, then fix every site found):
- `_capacity_probe_cache` (studio.py ~2543; read ~2893-2895; written
  ~2960-2962) guarded by `_capacity_probe_lock` (~2545) - check EVERY
  read and write holds the lock; the two-field `at`/`data` update must
  be atomic.
- `_platform_probe_cache` (~2544; `.get`/`[key] =` at ~2817/2822 and
  ~2836/2853) - the read-modify-write pattern needs the same minimal
  guard.
- Any OTHER module-level mutable (dict/list/global) reachable from
  do_GET/do_POST/do_OPTIONS - grep `^_[A-Za-z_]+ = ` and `global ` and
  enumerate what you find in the Result; file-backed state read fresh
  per request needs no lock.

## Read first

- `.agentsflower/tools/studio.py` the two caches above, every handler
  path that reaches them (capacity/model-probe endpoints)
- `.agentsflower/tests/test_studio.py` for handler fixtures

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Write-serialization policy beyond read safety (T-264's scope);
  endpoint semantics/payloads; server class choice (T-343's result);
  frontend files; other tools; state files.

## Acceptance criteria

- [ ] R-01: A GET observing shared state during a concurrent mutating
  request never sees a half-updated object - demonstrated with a
  deterministic mid-update fixture, not just code reading.
- [ ] R-02: Minimal synchronization only: no global write lock that
  re-serializes all mutating endpoints (that is T-264's job).
- [ ] R-03: Endpoint semantics, payloads and response content unchanged.
- [ ] R-04: Regression coverage executes a nonzero torn-read case
  (fails pre-fix, passes post-fix).

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err); ok=r.returncode==0 or (bad and len(bad)<=3 and set(bad) <= {'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing','test_wall_clock_timeout_kills_the_tree_and_records_an_error'}); sys.exit(0 if ok else 1)"`
- `git diff --check`

## Result
Outcome: completed
Change: d87efe0 on t-344-studio-read-safety
Files:
- .agentsflower/tools/studio.py - `probe_capacity` now stores `copy.deepcopy(data)` in `_capacity_probe_cache["data"]` (one line, studio.py:3112): the returned payload is no longer the same object the cache holds, so the handler's post-return mutation (`data["default_model"] = ...` at the /api/capacity/probe endpoint, studio.py:4308) cannot tear the snapshot a concurrent cached read deep-copies. Matches the convention `_single_platform_probe`/`_provider_probe` already use (`copy.deepcopy(p)` on store).
- .agentsflower/tests/test_studio.py - two deterministic regression tests in `TestCapacityHub`: `test_probe_payload_mutation_does_not_tear_shared_cache` (mutate returned payload as the handler does, re-read cache, expect clean snapshot) and `test_concurrent_get_never_sees_mid_update_cache_entry` (real ThreadingHTTPServer; refresh GET blocked mid-payload-mutation while a concurrent GET is served from the cache).
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (174 passed / 0 failed)
- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],...)"` -> pass (exit 0; no failures outside the tolerated flake set this run)
- `git diff --check` -> pass
Criteria:
- R-01: pass - the test `test_concurrent_get_never_sees_mid_update_cache_entry` runs a real concurrent GET served while the refresh request's payload is still mutating and sees a complete snapshot; verified to fail pre-fix by restoring the pre-change studio.py revision (the cached body carried the in-flight mid_update and default_model fields, FAILED failures=2), and to pass post-fix. evidence: .agentsflower/tests/test_studio.py
- R-02: pass - no new lock and no write serialization: the existing `_capacity_probe_lock` already guards every cache field access; the fix only unshares the stored object (deepcopy on store), leaving all endpoints fully concurrent.
- R-03: pass - endpoint semantics, payloads and response content unchanged: `probe_capacity` return contract, handler code, response keys and the `cached` flag are untouched; the whole test_studio.py suite is green (174/174).
- R-04: pass - evidence: .agentsflower/tests/test_studio.py (`test_probe_payload_mutation_does_not_tear_shared_cache` and `test_concurrent_get_never_sees_mid_update_cache_entry`): nonzero torn-read cases; both verified to fail pre-fix and pass post-fix in this attempt.
Module-level mutable state reachable from StudioHandler (audit enumeration, per contract):
- `_capacity_probe_cache` (dict, studio.py:2694): every read/write already inside `_capacity_probe_lock` (read at 3043-3046 returns `copy.deepcopy(cached)`; write at 3110-3113 updates `at`/`data`/`scope` atomically under one `with` block); the only defect was the stored `data` object being shared with the mutating response - fixed.
- `_platform_probe_cache` (dict, studio.py:2695): all four access sites (2967-2973, 2986-3004) hold `_capacity_probe_lock` and entries are installed whole under the lock with `copy.deepcopy(p)` - no change needed.
- `GENERIC_PROJECT_DIR_NAMES` (set), `SUGGESTED_LOCAL_MODELS` (list), `_PLATFORM_PROBES` (dict): never mutated after definition - read-only sharing is safe. Remaining module-level names are immutable (compiled regexes, tuples, Paths, scalars).
- No `global` statements, no `StudioHandler` class attributes, no `self.server.*` state; the `results` dict inside `probe_capacity` is local and join-gated before reads; file-backed state (attached_projects.json, project-models.json, .secrets.json) is read fresh per request and needs no lock per the contract.
Found, not fixed:
- `save_project_state` (called from `_provider_probe` and `probe_capacity`) and `save_attached_project` perform read-modify-write on JSON state files; concurrent mutating requests can interleave a lost update. Write atomicity is T-264's scope, excluded by this contract.
- The returned `data["local_free"]["suggested"]` still aliases the module constant `SUGGESTED_LOCAL_MODELS`; nothing mutates it, and the cache now holds a private deepcopy - recorded for awareness only.
- Pre-existing: the full suite intermittently fails `test_run_task` Windows fixture tests under a complete run; documented in state/known-issues.md. Not observed in this attempt's run.
Proposed memory updates:
- none
