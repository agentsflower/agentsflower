# T-347: _capacity_probe_cache read safety (F14a leaf)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-343, T-344
Independent check: tester
Branch: t-347-capacity-cache-safety
Worktree: E:/Projects/AgentFlow/worktrees/t-347-capacity-cache-safety
Resume: none

## Goal

Leaf of T-344 (still Jev Hard 1.83 -> per-cache leaves). After T-343
makes the Studio server concurrent, `_capacity_probe_cache`
(studio.py ~2543) can be read mid-update: the `at`/`data`/`scope`
fields are written in separate statements (~2960-2962) and read at
~2893-2895, so a concurrent GET could observe a torn `data`/`scope`
pair.

This leaf: ensure EVERY read and write of `_capacity_probe_cache`
holds `_capacity_probe_lock` (~2545) - or equivalent minimal
synchronization - so the multi-field update is atomic against reads.
Keep the probe behavior, TTL logic and response payloads unchanged.
Minimal guard only - do NOT serialize endpoints or touch
`_platform_probe_cache` (T-348 owns it).

## Read first

- `.agentsflower/tools/studio.py` `_capacity_probe_cache` declaration
  (~2543), all reads (~2880-2960) and the write block (~2955-2962),
  `_capacity_probe_lock` (~2545)
- `.agentsflower/tests/test_studio.py` for probe-fixture patterns

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- `_platform_probe_cache` (T-348); endpoint payloads; probe TTL/scope
  semantics; server class (T-343's result); other tools; state files.

## Acceptance criteria

- [ ] P-01: Every read and write of `_capacity_probe_cache` executes
  under the guard - enumerated in the Result with line refs.
- [ ] P-02: A deterministic concurrent read during a mid-update
  injection never observes torn `data`/`scope` fields.
- [ ] P-03: Probe behavior, TTL and response payloads unchanged.
- [ ] P-04: Regression coverage executes a nonzero torn-read guard
  (fails pre-fix, passes post-fix).

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
