# T-435: Review platform-probe singleflight (review tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-348
Independent check: none
Branch: t-435-review-t348
Worktree: E:/Projects/AgentFlow/worktrees/t-435-review-t348
Resume: none
Verifies: T-348 @ 12563fa49ddbf667100f10d092d30be6c342a1b4

## Goal

Independently review T-348 artifact 12563fa49ddbf667100f10d092d30be6c342a1b4: confirm the per-key singleflight on
_platform_probe_cache is correct and minimal - marker install inside the same lock
acquisition as the read, leader probes outside the lock, entry install + event under
the lock, failed-leader cleanup cannot remove a successor's marker, per-key isolation
preserved - and that the contract scope (no endpoint/payload/TTL changes) held. Read
the diff and the relevant code yourself.

## Read first

- `.agentsflower/tasks/T-348-platform-probe-cache-safety.md` (contract under test, Result at 12563fa49ddbf667100f10d092d30be6c342a1b4)
- `.agentsflower/tools/studio.py` (_platform_probe_cache singleflight, ~2970-3050)
- `.agentsflower/tests/test_studio.py` (TestCapacityHub concurrent tests)

## Allowed files

- `.agentsflower/tasks/.runtime/T-435.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of 12563fa49ddbf667100f10d092d30be6c342a1b4)

## Acceptance criteria

- R-01: [review] in `git show 12563fa49ddbf667100f10d092d30be6c342a1b4`, studio.py hunks implement marker-install/read/entry-replace/delete only inside `with _capacity_probe_lock:` blocks - cite line numbers
- R-02: [review] the probe call sites sit outside the lock; a failed leader deletes its marker only after an identity check and sets the event - cite the code
- R-03: [review] different keys cannot block each other (markers are per cache key) and TTL/payload/force/scope code paths are unchanged in the diff
- R-04: [review] the new tests carry the discriminating coverage Q-04 requires (nonzero pre-fix failures) - name which tests fail pre-fix and which are guard-only; only the two Allowed files changed; suite clean at 12563fa49ddbf667100f10d092d30be6c342a1b4

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (179 passed / 0 failed, 116.3s, exit 0; rerun independently by attempt 2 in the disposable checkout at 12563fa49ddbf667100f10d092d30be6c342a1b4, AGENTFLOW_TARGET=local) evidence: .agentsflower/tasks/.runtime/T-435.evidence/T-435.2.suite_result.txt
Criteria:
- R-01: pass - every `_platform_probe_cache` access sits inside a `with _capacity_probe_lock:` block and nowhere else (grep-verified, studio.py 2695-3050). `_single_platform_probe`: read + marker install in ONE acquisition (2970-2979), follower re-read (2981-2984), identity-checked delete + event.set (2989-2992), entry install + event.set (2994-2996). `_provider_probe`: same shape at 3010-3021, 3023-3026, 3042-3045, 3048-3050. Markers are never mutated in place, only installed/replaced/deleted. evidence: .agentsflower/tools/studio.py
- R-02: pass - probe call sites sit outside the lock: `_apply_quota_hold(_PLATFORM_PROBES[key](flow_root))` at 2986; `load_project_secrets`/`_probe_provider`/`save_project_state` at 3028-3039. Failed leader deletes its marker only after `_platform_probe_cache.get(cache_key) is marker` identity check (2990-2991, 3043-3044) then `marker["event"].set()` (2992, 3045) - a successor's marker survives, its followers are not stranded; a stale orphaned marker is also overwritten by the next store. `event.wait(_PLATFORM_PROBE_WAIT)` is outside the lock (2980, 3022). evidence: .agentsflower/tools/studio.py
- R-03: pass - markers are keyed by `cache_key` (`{scope}|{key}` at 2967, `{scope}|provider:{pid}` at 3002), so key A's marker cannot block key B (demonstrated by test_platform_probe_other_key_not_blocked). The diff changes only marker logic + the `_PLATFORM_PROBE_WAIT` constant + docstring: the TTL expression `not force and ent and now - ent["at"] < CAPACITY_PROBE_TTL`, deepcopy-on-store/read, `force` TTL-bypass, `scope` prefixing, return tuples, `_apply_quota_hold` and all payload assembly appear only as unchanged context lines; `git diff --check` clean. Disclosed nuance: a `force` caller now joins an in-flight probe (the `"event" in ent` branch precedes the `not force` branch) and a force marker displaces a still-fresh entry at install time - inherent to the pinned marker-in-slot design, disclosed in the T-348 Result; no endpoint/payload change. evidence: .agentsflower/tools/studio.py, .agentsflower/tasks/.runtime/T-435.evidence/T-435.diff_stat.txt
- R-04: pass - only the two Allowed files changed (`git show --stat`: studio.py +78/-16, test_studio.py +199/-0) and the suite is clean at 12563fa (179/179, rerun above). Per-test pre-fix status, verified empirically by re-running each scenario against the pre-fix module extracted at 12563fa^ and re-confirmed against pre-fix source in this attempt: (1) test_concurrent_platform_probe_runs_once_per_key - fails pre-fix (calls=2, both callers probe); (2) test_platform_probe_other_key_not_blocked - GUARD-ONLY: passes pre-fix because pre-fix probes never held the lock; it discriminates serialized/shared-marker variants of the new mechanism, not the pre-fix bug; (3) test_platform_probe_failed_leader_releases_followers - fails pre-fix (`assertIn("event", _platform_probe_cache["fk"])` -> KeyError; behavioral fallback assertions also hold pre-fix); (4) test_platform_probe_follower_timeout_runs_own_probe - errors pre-fix (`_PLATFORM_PROBE_WAIT` does not exist pre-fix -> AttributeError, confirmed in pre-fix source); (5) test_concurrent_provider_probe_runs_once_per_key - fails pre-fix (calls=2). The discriminating coverage Q-04 requires is present in duplicate: tests 1 and 5 are nonzero concurrent-staleness behavioral failures covering both access sites. Note for the Orchestrator: attempt 1 marked this partial reading the criterion as "every new test must fail pre-fix"; this attempt reads the criterion on its own terms - it requires nonzero pre-fix failures AND asks to name which tests are guard-only, so a named guard-only test (test 2) does not violate it. evidence: .agentsflower/tasks/.runtime/T-435.evidence/T-435.prefix_discrimination_output.txt, .agentsflower/tasks/.runtime/T-435.evidence/T-435.2.suite_result.txt
New defects (outside the task):
- none in the artifact. Observations only: (a) during a force re-probe the fresh entry is displaced by the marker immediately, so concurrent non-force readers wait on the event instead of TTL-hitting the old entry - bounded wait, contract-pinned design; (b) tests 3/4 discriminate partly via white-box internals, so a future equally-correct refactor (different marker shape, renamed constant) would break them without a behavior regression.
Cannot verify, needs:
- nothing; all criteria verifiable locally.
Proposed memory updates:
- review criteria that demand "name the pre-fix failure each test would hit" should expect guard tests of the new mechanism (no pre-fix failure exists); here 4/5 fail pre-fix and test 2 guards against serialized/shared-marker variants only.
