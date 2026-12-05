# T-451: Review serialized Studio writes incl. probe paths (review tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-449
Independent check: none
Branch: t-451-review-t449
Worktree: E:/Projects/AgentFlow/worktrees/t-451-review-t449
Resume: none
Verifies: T-449 @ e77ebaee52389a2b252dfa6461e3d81ccb97ac06

## Goal

Independently review T-449 artifact e77ebaee52389a2b252dfa6461e3d81ccb97ac06 by checklist: (1) `git show
e77ebaee52389a2b252dfa6461e3d81ccb97ac06` and `git show c90676c918aaff0c1ce37405dcc973fcfc33af57` - the full
artifact carries T-264's verified serialized writes plus the probe-path fix; (2) confirm `_provider_probe` and
`probe_capacity` now hold `_project_write_lock` across the full read-modify-write of project state - fresh state
is re-read inside the lock and probe-derived fields merged onto it before save, so a mid-probe mutation cannot
be reverted and a provider removed mid-probe is not resurrected; (3) confirm probe semantics/caching/TTL, the
T-344/T-348 machinery, endpoint semantics and payloads are unchanged; (4) confirm the new tests are
discriminating (fail on the c90676c behavior); (5) run the task's Checks in a disposable checkout and record
results.

## Read first

- `.agentsflower/tasks/T-449-serialized-studio-writes-probe-fix.md` (contract under test, Result at e77ebaee52389a2b252dfa6461e3d81ccb97ac06)
- `.agentsflower/tasks/T-447-review-t264.md` (the R-01 finding this fixes)
- `.agentsflower/tools/studio.py` (`_project_write_lock`, `_write_text_atomic`, `_provider_probe`, `probe_capacity`)
- `.agentsflower/tests/test_studio.py` (`TestSerializedStudioWrites`)

## Allowed files

- `.agentsflower/tasks/.runtime/T-451.evidence/` (evidence output only; name files `T-451.*`)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of e77ebaee52389a2b252dfa6461e3d81ccb97ac06)

## Acceptance criteria

- R-01: [review] in `_provider_probe` and `probe_capacity` the project-state read-modify-write is fully inside `_project_write_lock`: the probe's updates are collected unlocked, then merged onto freshly-read state under the lock before `_write_text_atomic` persists; no state dict loaded before the lock is saved afterwards
- R-02: [review] a provider removed mid-probe is not resurrected by the merge (the merge skips missing provider entries or equivalent); a concurrent toggle/add/remove committed mid-probe survives the probe save
- R-03: [review] probe semantics, caching, TTL, `_apply_project_state` inputs, endpoint dispatch and payloads unchanged; T-264's locked writes and atomic persistence untouched; reads still lock-free
- R-04: [review] the new race tests are discriminating (fail against c90676c behavior, pass after the fix); only the two Allowed files changed across the artifact; suite clean at e77ebaee52389a2b252dfa6461e3d81ccb97ac06

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (204 passed / 0 failed, 128.0s, at e77ebaee52389a2b252dfa6461e3d81ccb97ac06; evidence: .agentsflower/tasks/.runtime/T-451.evidence/T-451.test_studio-suite.log). Ran in the launcher-created disposable checkout worktrees/t-449-serialized-studio-writes-probe-fix.t-451 (detached HEAD at the Verifies commit; the named Worktree folder t-451-review-t449 does not exist - launcher naming, not an artifact defect).
Criteria:
- R-01: pass - `_provider_probe` (studio.py:3056-3070) collects probe-derived fields into `updates` unlocked, then inside `_project_write_lock` calls `load_project_state` for fresh state, merges `updates` onto `fresh.providers[pid]` and saves; the dict loaded at function entry (:3029) is never saved afterwards. `probe_capacity` (studio.py:3155-3180) does the same per-provider via `updates[pid]`, with the fresh re-read, merge and single `save_project_state` all inside the lock; the entry-loaded `state` (:3114) is only iterated, never persisted.
- R-02: pass - a provider removed mid-probe is not resurrected: `_provider_probe` merges only `if target is not None`, `probe_capacity` applies `upd` only `if pid in providers` and skips the save entirely when nothing merged (`merged` flag). A concurrent mutation committed mid-probe survives because the persisted dict is the one re-read inside the lock; proven live by the two new gated race tests that commit a real POST /api/capacity/project-toggle while `_probe_provider` is held (both green in the 204/204 suite run).
- R-03: pass - `git diff c90676c..e77ebae` changes only the two save blocks; `_probe_provider` calls, `live_probe` gating, the marker/fan-in `_platform_probe_cache` machinery, `CAPACITY_PROBE_TTL`, `_capacity_probe_cache` writes, payload construction and endpoint dispatch unchanged. `_apply_project_state` reads only `platforms`/`models` keys (studio.py:3338-3347), never `providers`, so no longer mutating the entry-state providers in place is unobservable to it. `save_project_state` still routes `_write_json` -> `_write_text_atomic` inside the lock; reads stay lock-free (no reader lock added anywhere).
- R-04: pass - discriminating tests verified: with studio.py swapped to the c90676c version in the disposable checkout (restored after, `git status` clean), both new tests fail with `AssertionError: None != False : mid-probe toggle was reverted by the probe's stale save` (evidence: .agentsflower/tasks/.runtime/T-451.evidence/T-451.discrimination-c90676c.log), and pass at e77ebae. `git show --stat e77ebae` lists only the two Allowed files; `git rev-parse e77ebae^` = c90676c918aaff0c1ce37405dcc973fcfc33af57, so the artifact carries T-264's verified serialized writes plus only this fix; suite 204/204 OK at e77ebae.
New defects (outside the task):
- none
Cannot verify, needs:
- none
Proposed memory updates:
- none
