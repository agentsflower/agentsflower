# T-348: _platform_probe_cache + residual globals read safety (F14a leaf)

Role: developer
Tool: devin
Model: swe-2-max
Stage: 10
Depends on: T-343, T-344, T-347
Independent check: tester
Branch: t-348-platform-cache-safety
Worktree: E:/Projects/AgentFlow/worktrees/t-348-platform-cache-safety
Resume: none

## Goal

Leaf of T-344 (still Jev Hard 1.83 -> per-cache leaves). After T-343
makes the Studio server concurrent, `_platform_probe_cache`
(studio.py ~2544) has a read-modify-write pattern: `.get` then
`[key] = {...}` at ~2817/2822 and ~2836/2853 - a concurrent request
could read a stale entry or overwrite another thread's fresh write.

This leaf: add the minimal synchronization so
`_platform_probe_cache`'s check-then-set pattern is atomic per key,
AND complete the residual audit T-344 requires: enumerate every OTHER
module-level mutable (dict/list/global) reachable from do_GET/do_POST/
do_OPTIONS (grep `^_[A-Za-z_]+ = ` and `global `), confirm each is
either read-fresh-per-request file state or adequately guarded, and
list the enumeration in the Result. Keep probe behavior, TTLs and
payloads unchanged.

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
