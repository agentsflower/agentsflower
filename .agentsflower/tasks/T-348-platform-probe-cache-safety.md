# T-348: _platform_probe_cache + residual globals read safety (F14a leaf)

Role: developer
Tool: devin
Model: swe-2-max
Stage: 10
Depends on: T-344
Independent check: tester
Branch: t-348-platform-cache-safety
Worktree: E:/Projects/AgentFlow/worktrees/t-348-platform-cache-safety
Resume: none

## Goal

Leaf of T-344 (per-cache leaf). State after T-343 + T-344: every access to
`_platform_probe_cache` already holds `_capacity_probe_lock`, but the
check-then-set pattern spans TWO separate acquisitions - read under the
lock (studio.py ~2967-2968 / ~2986-2987), probe outside it, store under a
second acquisition (~2972-2973 / ~3003-3004). Two concurrent requests for
the same key can both miss, both run the probe, and both store - duplicate
probe work plus last-writer-wins.

This leaf (pinned mechanism): make the per-key probe singleflight. Under
`_capacity_probe_lock`, the read side atomically either returns a fresh
cached entry OR installs a pending marker for that key carrying a
`threading.Event`; the first caller runs the probe OUTSIDE the lock, then
under the lock replaces the marker with the complete entry (deepcopy, as
today) and sets the Event; concurrent followers wait on the Event (bounded
wait, then fall back to their own probe path on timeout/error) and return
the completed entry. A probe for key A must never block a probe for key B
and no probe ever runs under the lock. Probe behavior, TTLs, payloads and
endpoint semantics unchanged. A failed leader probe must clear its marker
so followers are not stranded.

Residual audit (confirm, do not redo): T-344 already enumerated every
module-level mutable reachable from the handlers (verified by T-432/T-433).
Re-confirm its enumeration still holds for `_platform_probe_cache` after
your change (pending markers are guarded by the same lock) and list it in
the Result; if your change introduces a new module-level mutable, apply the
same minimal-guard convention.

## Read first

## Read first

## Read first

- `.agentsflower/tools/studio.py` `_platform_probe_cache` (~2544) and
  its two access sites (~2790-2900), `_capacity_probe_lock` precedent
- `.agentsflower/tests/test_studio.py` for probe-fixture patterns

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- `_capacity_probe_cache` (T-347); endpoint payloads; probe
  TTL/scope semantics; server class (T-343); other tools; state files.

## Acceptance criteria

- [ ] Q-01: `_platform_probe_cache` check-then-set is atomic per key
  under concurrency - demonstrated with a deterministic concurrent
  injection.
- [ ] Q-02: The Result enumerates every module-level mutable reachable
  from handlers and states why each is safe (fresh-per-request) or
  how it is guarded.
- [ ] Q-03: Probe behavior, TTL and response payloads unchanged.
- [ ] Q-04: Regression coverage executes a nonzero concurrent-staleness
  case (fails pre-fix, passes post-fix).

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: 12563fa on t-348-platform-cache-safety
Files:
- .agentsflower/tools/studio.py - per-key singleflight on `_platform_probe_cache`: under `_capacity_probe_lock` the read side now returns a fresh `{at,data}` entry, follows a pending `{"event": Event}` marker, or installs its own marker and leads. The leader probes OUTSIDE the lock, then under the lock replaces the marker with `{"at","data": deepcopy(p)}` and sets the event; a failed leader deletes only its own marker (identity check) and sets the event so followers fall back instead of stranding. Followers wait bounded (`_PLATFORM_PROBE_WAIT = CLI_PROBE_TIMEOUT + 15`, studio.py:2697), then run their own probe path on timeout/error. Same shape applied to `_provider_probe`, gated by its existing `live_probe` flag. No probe runs under the lock; markers are per key so key A never blocks key B.
- .agentsflower/tests/test_studio.py - five deterministic regression tests in `TestCapacityHub` (lines ~2088-2284): same-key dedupe, per-key non-blocking, failed-leader release, bounded-wait fallback, provider-path dedupe.
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (179 passed / 0 failed; first run hit the documented Windows temp-fixture flake once in unrelated `test_register_pool_serializes_concurrent_mint`, passes isolated and on clean rerun)
- `python -m unittest discover -s .agentsflower/tests` -> pass (912 ran / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- Q-01: pass - check-then-set is atomic per key: the marker install happens inside the same lock acquisition as the read, so a second caller sees either a fresh entry or a pending marker and follows it. Deterministic concurrent injection: `test_concurrent_platform_probe_runs_once_per_key` and `test_concurrent_provider_probe_runs_once_per_key` hold the leader inside the probe stub while a concurrent caller arrives - exactly 1 probe runs and the follower is served the completed entry. evidence: .agentsflower/tests/test_studio.py, .agentsflower/tools/studio.py
- Q-02: pass - enumeration below; pending markers live inside `_platform_probe_cache` and are guarded by the same `_capacity_probe_lock` on every access; the only new module-level name is the immutable scalar `_PLATFORM_PROBE_WAIT`. evidence: .agentsflower/tools/studio.py
- Q-03: pass - probe functions, `CAPACITY_PROBE_TTL` check, deepcopy-on-store/read, `force`/`scope` semantics, return tuples and `probe_capacity` payload assembly are unchanged (leader still returns `(p, False)`, TTL hit still `(deepcopy, True)`; a follower returns `False` like the pre-change concurrent second caller, since its read side found no completed entry). Endpoint paths untouched; whole test_studio.py suite green 179/179. evidence: .agentsflower/tools/studio.py
- Q-04: pass - `test_concurrent_platform_probe_runs_once_per_key` verified to fail pre-fix (studio.py change stashed: `AssertionError: 2 != 1 - second caller ran a duplicate probe`) and pass post-fix; `test_concurrent_provider_probe_runs_once_per_key` covers the second access site the same way. evidence: .agentsflower/tests/test_studio.py
Module-level mutable state reachable from StudioHandler (audit re-enumeration, T-344 carried forward):
- `_platform_probe_cache` (dict, studio.py:2695): every access now under `_capacity_probe_lock` (single probe site studio.py:2970-2996, provider site 3010-3050). Values are completed `{"at","data"}` entries or transient `{"event": Event}` pending markers; both are installed, replaced or deleted only while holding the lock, marker dicts are never mutated in place, and `data` is deepcopied on store and on read - no torn or duplicate check-then-set remains.
- `_capacity_probe_cache` (dict, studio.py:2694): every access under `_capacity_probe_lock` (read 3089-3092, write 3156-3159); unchanged - T-347's scope.
- `GENERIC_PROJECT_DIR_NAMES` (set:98), `SUGGESTED_LOCAL_MODELS` (list:2699), `_PLATFORM_PROBES` (dict:2942): never mutated after definition - read-only sharing is safe.
- `_capacity_probe_lock` (Lock:2696): the guard object itself. `_PLATFORM_PROBE_WAIT` (int:2697): new immutable bound constant. Remaining module-level names are immutable (compiled regexes `_DEVIN_*`/`_CLI_MODEL_SKIP`/`_RESEARCH_NUM_RE`/`_REF_RES_RE`/`_FORK_RES_RE`, tuples, Paths, scalars).
- No `global` statements, no `StudioHandler` class attributes, no `self.server.*` shared state; the `results` dict inside `probe_capacity` is local and join-gated before reads; file-backed state (attached_projects.json, project-models.json, .secrets.json) is read fresh per request, `register.lock` serializes pool registration.
Found, not fixed:
- `save_project_state` (called from `_provider_probe` and `probe_capacity`) still performs unguarded read-modify-write on project-models.json - a concurrent mutating request can lose an update. Write atomicity is T-264's scope (same residual T-344 recorded).
- A force caller now joins an already in-flight probe for its key instead of launching a second one; the in-flight result is fresh, so refresh semantics hold and `cached` stays `False`.
Proposed memory updates:
- `test_register_pool_serializes_concurrent_mint` observed once in the documented Windows temp-fixture flake class (FileNotFoundError reading the temp tasks.md mid-race in a full-suite run; passed isolated and on verbatim rerun) - extends the flake set listed in state/known-issues.md.
