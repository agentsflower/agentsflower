# T-344: Studio HTTP read safety under concurrency (F14a, decomposed)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-343, T-263
Independent check: tester
Branch: t-344-studio-read-safety
Worktree: E:/Projects/AgentFlow/worktrees/t-344-studio-read-safety
Resume: none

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
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
