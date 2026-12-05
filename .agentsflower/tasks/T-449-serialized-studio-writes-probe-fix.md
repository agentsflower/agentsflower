# T-449: Close probe-path stale-state clobber on the verified serialized-writes artifact

Role: developer
Tool: devin
Model: swe-2-max
Stage: 10
Depends on: none
Independent check: tester
Branch: t-449-serialized-studio-writes-probe-fix
Worktree: E:/Projects/AgentFlow/worktrees/t-449-serialized-studio-writes-probe-fix
Resume: c90676c918aaff0c1ce37405dcc973fcfc33af57

## Goal

T-264 was rejected solely on the T-447 reviewer's R-01 finding (Verdict partial
on c90676c918aaff0c1ce37405dcc973fcfc33af57): `_provider_probe` (studio.py:3064)
and `probe_capacity` (studio.py:3164) take `_project_write_lock` only around
`save_project_state` while `load_project_state` runs unlocked at function entry
(studio.py:3029, :3110), so a mutation committed during a live probe is clobbered
when the probe persists its stale whole-state dict. Every other enumerated
mutation entry point was verified fully locked (R-02/R-03/R-04 pass; the artifact
otherwise verified and preserved).

Move this task's new branch onto the preserved artifact commit
c90676c918aaff0c1ce37405dcc973fcfc33af57 (git reset --hard from the
launcher-created start, clean tree), then repair: in both probe paths the
read-modify-write of project state must hold `_project_write_lock` for its full
critical section - re-read the current state inside the lock before saving
(re-load or merge the probe's fields onto the fresh dict), so a mid-probe
concurrent mutation can never be reverted by a stale snapshot. Do not change
probe semantics, caching, TTL or the T-344/T-348 machinery. Extend the
concurrency coverage with a discriminating case: a real mutation committed while
a probe is in flight must survive the probe's subsequent save.

## Read first

- `.agentsflower/tasks/T-264-serialized-studio-writes.md` (original contract + Result at c90676c)
- `.agentsflower/tasks/T-447-review-t264.md` (the R-01 finding, exact lock/load line numbers)
- `.agentsflower/tools/studio.py` (`_project_write_lock`, `_write_text_atomic`, `_provider_probe`, `probe_capacity`)
- `.agentsflower/tests/test_studio.py` (`TestSerializedStudioWrites` - extend it)

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] S-01: Concurrent write requests serialize (prove via a real 2-writer race test).
- [ ] S-02: A reader mid-write observes only complete states (atomic replace or lock coverage).
- [ ] S-03: Single-request write/read behavior unchanged.
- [ ] S-04: Regression coverage executes nonzero concurrency cases.
- [ ] S-05: A mutation committed while `_provider_probe` or `probe_capacity` is in flight is not reverted by the probe's later save - the probe merges/re-reads under `_project_write_lock`; prove with a discriminating race test that fails on the c90676c behavior and passes after the fix.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: e77ebae on t-449-serialized-studio-writes-probe-fix
Files:
- .agentsflower/tools/studio.py - `_provider_probe` and `probe_capacity` no longer persist the state dict loaded at function entry; probe-derived field changes (models, reachable) are collected into an updates map, then inside `_project_write_lock` the state is re-read, updates merged onto the fresh provider entries (skipped if the provider was removed mid-probe, nothing resurrected), and saved - a mid-probe mutation can no longer be reverted
- .agentsflower/tests/test_studio.py - two S-05 race tests gate `_probe_provider` while a real POST /api/capacity/project-toggle commits mid-probe (`test_provider_probe_save_keeps_mid_probe_mutation`, `test_probe_capacity_save_keeps_mid_probe_mutation`) plus shared seed/gate/assert helpers; each asserts the mid-probe mutation survives and the probe's own provider fields persist
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> fail (946 ran / 1 failed / 6 skipped; sole failure test_dashboard.test_demo_task_fields_match_pre_roadmap_build is a pre-existing ambient TZ-offset fixture flake outside the Allowed files - fails identically on the clean c90676c baseline with studio.py+test_studio.py stashed; same flake class documented in T-264's Result)
- `git diff --check` -> pass (clean)
Criteria:
- S-01: pass - unchanged from T-264: `test_two_concurrent_toggle_posts_serialize` green (real 2-writer race; lock-disabled control leg loses the update)
- S-02: pass - unchanged: `test_reader_mid_write_observes_only_complete_state` green; persisted writes still route `_write_text_atomic` (tempfile + os.replace) inside the lock, no reader lock added
- S-03: pass - probe semantics, caching, TTL, payloads untouched; `_apply_project_state` reads only state platforms/models (never providers), so dropping the in-place provider mutations changes nothing it sees; every test touching the diff is green
- S-04: pass - both new tests execute a real gated mid-probe HTTP mutation race against a live ThreadingHTTPServer
- S-05: pass - discrimination run: with studio.py reverted to c90676c both new tests fail (`AssertionError: None != False : mid-probe toggle was reverted by the probe's stale save`); with the fix both pass - probes merge their fields onto state re-read under `_project_write_lock`
Found, not fixed:
- test_dashboard.test_demo_task_fields_match_pre_roadmap_build fails on this box (createdAt rendered +02:00 vs fixture +03:00 - same instant, seasonal TZ/DST ambient flake); pre-existing on c90676c, outside Allowed files
Proposed memory updates:
- known-issues: the dashboard demo createdAt TZ fixture flake is reproducible under winter (DST-off) local TZ on this box, not only intermittently; consider normalizing the fixture to instant comparison
