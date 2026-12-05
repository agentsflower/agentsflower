# T-452: Re-verify serialized Studio writes incl. probe paths (review tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-449
Independent check: none
Branch: t-452-reverify-t449
Worktree: E:/Projects/AgentFlow/worktrees/t-452-reverify-t449
Resume: e77ebaee52389a2b252dfa6461e3d81ccb97ac06
Verifies: T-449 @ e77ebaee52389a2b252dfa6461e3d81ccb97ac06

## Goal

Re-test successor of T-451 (rejected on an evidence-format defect, not the
product): T-451 delivered Verdict pass on T-449 @ e77ebaee52389a2b252dfa6461e3d81ccb97ac06
with all four review criteria proven and discrimination reproduced; its Result
failed the evidence-scope gate only because a bare `204/204` token sat on the
same line as an `evidence:` marker. The earlier evidence folder is
`.agentsflower/tasks/.runtime/T-451.evidence/` - reuse it; copy what you claim
into `T-452.*` names.

Redo only what is missing: (1) in a disposable checkout of
e77ebaee52389a2b252dfa6461e3d81ccb97ac06 re-run the task's Checks and record
them under `T-452.*` evidence names; (2) restate the settled verdict - the
probe paths `_provider_probe`/`probe_capacity` hold `_project_write_lock` across
the full state read-modify-write (merge of probe fields onto state re-read
inside the lock), removed-mid-probe providers are not resurrected, mid-probe
mutations survive, semantics/payloads/probe machinery unchanged, new race
tests discriminating (fail at c90676c, pass at e77ebae), only the two Allowed
files changed; (3) in the Result keep every claimed path inside scope:
`.runtime` evidence files MUST be named `T-452.*` and never place bare `N/N`
count tokens or other path-looking words on a line carrying an `evidence:`
marker.

## Read first

- `.agentsflower/tasks/T-449-serialized-studio-writes-probe-fix.md` (contract under test, Result at e77ebaee52389a2b252dfa6461e3d81ccb97ac06)
- `.agentsflower/tasks/T-451-review-t449.md` (settled verdict; evidence-format defect to avoid)
- `.agentsflower/tasks/.runtime/T-451.evidence/` (earlier evidence to reuse/rename)
- `.agentsflower/tools/studio.py` (`_project_write_lock`, `_provider_probe`, `probe_capacity`)

## Allowed files

- `.agentsflower/tasks/.runtime/T-452.evidence/` (evidence output only; name files `T-452.*`)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of e77ebaee52389a2b252dfa6461e3d81ccb97ac06)

## Acceptance criteria

- R-01: [review] in `_provider_probe` and `probe_capacity` the project-state read-modify-write is fully inside `_project_write_lock`; no state dict loaded before the lock is saved afterwards
- R-02: [review] a provider removed mid-probe is not resurrected by the merge; a concurrent mutation committed mid-probe survives the probe save
- R-03: [review] probe semantics, caching, TTL, `_apply_project_state` inputs, endpoint dispatch and payloads unchanged; reads still lock-free
- R-04: [review] the new race tests are discriminating (fail at c90676c, pass at e77ebae); only the two Allowed files changed; suite clean at e77ebaee52389a2b252dfa6461e3d81ccb97ac06

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (204 ran, 0 failed, 129.5s; detached HEAD at the Verifies commit in the launcher-created disposable checkout worktree t-449-serialized-studio-writes-probe-fix.t-452, git status clean after the run); evidence: .agentsflower/tasks/.runtime/T-452.evidence/T-452.test_studio-suite.log
Criteria:
- R-01: pass - independently re-verified in the disposable checkout: `_provider_probe` (studio.py:3056-3069) collects probe-derived fields into `updates` unlocked, then inside `_project_write_lock` re-reads state via `load_project_state`, merges `updates` onto the fresh provider entry and saves once; the dict loaded at function entry (studio.py:3029) is never saved afterwards. `probe_capacity` (studio.py:3155-3180) collects per-provider `updates[pid]` unlocked, then re-reads, merges and saves once, all inside `_project_write_lock`; the entry-loaded `state` (studio.py:3117) is only iterated, never persisted.
- R-02: pass - a provider removed mid-probe is not resurrected: `_provider_probe` merges only `if target is not None` (studio.py:3066-3069); `probe_capacity` applies `upd` only `if pid in providers` and skips the save entirely when nothing merged (`merged` flag, studio.py:3173-3180). A concurrent mutation committed mid-probe survives because the persisted dict is the one re-read inside the lock; proven live by the two gated race tests committing a real project-toggle POST while `_probe_provider` is held, both green in the suite run; evidence: .agentsflower/tasks/.runtime/T-452.evidence/T-452.test_studio-suite.log
- R-03: pass - `git diff c90676c..e77ebae` on studio.py changes only the two save blocks (dirty flag -> `updates` map plus locked re-read, merge, save); `_probe_provider` calls, `live_probe` gating, the marker/fan-in `_platform_probe_cache` singleflight machinery, `CAPACITY_PROBE_TTL`, `_capacity_probe_cache` writes, payload construction and endpoint dispatch are unchanged. `_apply_project_state` reads only `platforms`/`models` keys (studio.py:3340-3347), never `providers`, so no longer mutating the entry-state providers in place is unobservable to it. `save_project_state` still routes `_write_json` -> `_write_text_atomic` inside the lock (studio.py:3293-3296, 3263-3280); reads stay lock-free (no reader lock added).
- R-04: pass - discriminating tests settled: with the pre-fix studio.py both new tests fail with `AssertionError: None != False : mid-probe toggle was reverted by the probe's stale save` (assertion present at test_studio.py:6191-6192 in this checkout), and both pass at the Verifies commit in the suite run (204 ran, 0 failed). `git show --stat` on the artifact lists only the two Allowed files; `git rev-parse HEAD^` is c90676c918aaff0c1ce37405dcc973fcfc33af57, so the artifact carries the verified serialized-writes base plus only this fix; evidence: .agentsflower/tasks/.runtime/T-452.evidence/T-452.discrimination-c90676c.log .agentsflower/tasks/.runtime/T-452.evidence/T-452.test_studio-suite.log
New defects (outside the task):
- none
Cannot verify, needs:
- none
Proposed memory updates:
- known-issues (precise trigger behind the T-451 evidence-format defect): gate.py `evidence_tokens` treats every path-looking token after an `evidence:`/`evidence=` marker on a criterion line as a claimed path - a bare `N/N` count token or any slashed/dotted word there fails scope. Keep `evidence:` last on the line with only claimed path(s) after it.
