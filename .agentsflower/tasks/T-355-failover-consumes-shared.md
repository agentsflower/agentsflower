# T-355: Failover consumes shared candidate source (F11b leaf)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-354
Independent check: tester
Branch: t-355-failover-consumes-shared
Worktree: E:/Projects/AgentFlow/worktrees/t-355-failover-consumes-shared
Resume: none

## Goal

Consumer leaf of T-256 (Jev Hard 1.78 -> T-354 + T-355).
`failover.py`'s `resolve_failover_candidate` currently draws from its
own static `FAILOVER_TIERS` table - a duplicate of route.py's
selection data. Replace it with T-354's shared candidate-selection
result so failover and routing draw from ONE source: a locally-
unsupported backend is never offered as a failover candidate, and
held/limited candidates are skipped or honestly reported exactly as
routing reports them.

Scope: `.agentsflower/tools/failover.py` (the switch + any
compatibility shim FAILOVER_TIERS callers still need) and its tests.
The shared API itself belongs to T-354 - do not modify route.py/tick.py.

Attempt-1 finding (artifact a6c6b85, implementation complete and
committed): the only whole-suite breakage is two stale assertions in
`test_local_adapter.py TestFailoverProtocol`, written for the OLD
static-table semantics U-02 forbids. This attempt is mechanical (~15 changed lines in one test file; assertion targets are
dictated below - no design judgment needed):

- `test_failover_tier_1_to_tier_2` asserts
  `resolve_failover_candidate("devin","swe-2-high")` returns codex/tier 2.
  Under unified selection codex is usable_locally=False (held until
  2026-10-17, no executable on host), so the resolve MUST NOT return it.
  Rewrite the assertion to match the shared-selection result
  (`route.shared_failover_candidates`): either the first usable
  candidate per shared order, or result 'wait' with codex honestly
  reported held/missing - assert whichever the shared result yields for
  the fixture's real catalog.
- `test_failover_tier_2_to_tier_3_local` asserts
  `resolve_failover_candidate("codex","gpt-6.1-sol")` returns local/tier 3
  although usable devin cloud candidates exist. Rewrite it to assert the
  shared result's first usable candidate after skipping the failed
  <codex, gpt-6.1-sol> pair, or 'wait' if none is usable.
- Keep every other TestFailoverProtocol assertion byte-identical; move
  nothing else. If a rewritten case needs a richer fixture, build it in
  the test (no new files).

## Read first

- `.agentsflower/tools/failover.py` `resolve_failover_candidate`,
  `FAILOVER_TIERS`
- `.agentsflower/tools/route.py` T-354's shared selection result
- `.agentsflower/tests/test_failover.py`, `test_route.py`

## Allowed files

- `.agentsflower/tools/failover.py`
- `.agentsflower/tests/test_failover.py`
- `.agentsflower/tests/test_local_adapter.py` (TestFailoverProtocol
  failover assertions only - rewrite for unified selection; leave every
  other case untouched)

## Do not touch

- `route.py`, `tick.py`, other tests (T-354); other tools, state
  files, remotes; everything in test_local_adapter.py outside
  TestFailoverProtocol's failover-behavior assertions.

## Acceptance criteria

- [ ] U-01: `resolve_failover_candidate` draws candidates from the
  shared routing result - `FAILOVER_TIERS` as an independent source
  of truth is gone (a kept constant is only a compatibility shim,
  documented as such).
- [ ] U-02: A backend unsupported locally is never returned as a
  failover candidate - demonstrated with a fixture where the static
  table WOULD have offered it.
- [ ] U-03: Held/limited candidates are skipped or honestly reported
  identically to routing's report for the same state.
- [ ] U-04: Regression coverage executes nonzero unified-selection
  cases including the unsupported-backend and held-candidate paths.

## Checks

- `python -c "import re,subprocess,sys;r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True);err=r.stderr or '';bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err);ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad)<={'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing'});sys.exit(0 if ok else 1)"` (tolerates ONLY the two named known-bad tests: the residual watchdog escape and the dry-run fixture isolation defect tracked as T-369; any other failure or >2 fails the check)
- `git diff --check`

## Result
Outcome: completed
Change: d563328 on t-355-failover-consumes-shared
Files:
- .agentsflower/tools/failover.py - resolve_failover_candidate draws candidates from route.shared_failover_candidates(route._config()), T-354's single selection source: the ordered list skips the failed <tool, model> pair and every usable_locally=False entry (held/missing); the first usable candidate returns with its resolved model/effort/resolved_tier; local zero-cost stays the emergency fallback; the 'wait' result reports each candidate's option/state/reason/held_until exactly as the shared result computes them, plus the 'excluded' map and a failed-marker. FAILOVER_TIERS remains only as a documented status-display shim for get_failover_status()/the status printer - no selection logic reads it.
- .agentsflower/tests/test_failover.py - the isolation fixture factored into _IsolatedEnv (TestFailoverStatus unchanged in behavior); new TestSharedFailoverResolution (8 tests): shared-order selection, failed-pair skip, unsupported-backend 'wait' report, held-group skip, 'wait' report asserted identical to route.shared_failover_candidates output, local fallback, empty-catalog degradation, real-catalog integration.
- .agentsflower/tests/test_local_adapter.py - TestFailoverProtocol rewritten for unified selection (the two stale static-table assertions only): the class now runs on test_failover._IsolatedEnv (empty hold registry, no AGENTFLOW_<TOOL> overrides, devin the only CLI on PATH, live local probe) and both failover cases assert the shared result's first usable candidate after skipping the failed pair, computed live from route.shared_failover_candidates(route._config()) - for the real catalog that is devin-claude-sonnet-5.5/claude-sonnet-5-5-high for resolve("devin","swe-2-high") and devin-swe-2/swe-2-high for resolve("codex","gpt-6.1-sol"); codex is explicitly asserted never returned (U-02's regression: the static table's tier-2 answer). test_transfer_session_context_preserves_and_annotates is byte-identical; nothing outside TestFailoverProtocol's failover behavior moved.
Checks:
- `python -c "import re,subprocess,sys;r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True);err=r.stderr or '';bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err);ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad)<={'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing'});sys.exit(0 if ok else 1)"` -> pass (811 ran / 0 failed, 6 skipped; suite stderr has no FAIL/ERROR lines)
- `git diff --check` -> pass
- focused: `python -m unittest discover -s .agentsflower/tests -p "test_local_adapter.py"` -> pass (23 passed / 0 failed)
Criteria:
- U-01: pass - selection reads route.shared_failover_candidates (.agentsflower/tools/failover.py); FAILOVER_TIERS is kept only as a documented display shim and is referenced solely by get_failover_status and the status printer; no selection logic consumes it.
- U-02: pass - usable_locally=False candidates are never returned; TestSharedFailoverResolution.test_unsupported_backend_is_never_returned uses a catalog where codex-remote is statically eligible but has no executable (the exact offer the static table's tier 2 made) and the result is 'wait' with codex honestly reported 'missing'; the rewritten TestFailoverProtocol asserts the real-catalog resolve never returns codex.
- U-03: pass - held/missing candidates are skipped during selection and, when nothing usable remains, 'wait' reports option/state/reason/held_until verbatim from the shared result; test_wait_reports_routing_states_identically asserts the report equals route.shared_failover_candidates' own output field-for-field.
- U-04: pass - TestSharedFailoverResolution executes 8 unified-selection cases including the unsupported-backend and held-candidate paths (test_failover.py 14/14 green), and the two rewritten TestFailoverProtocol cases execute unified selection against the real catalog (first-usable-after-failed-pair both directions).
Found, not fixed:
- resolve's 'tier' value for a cloud result is now the resolved effort-tier name (e.g. 'high'); local keeps 3 and 'wait' keeps 0 - transfer_session_context interpolates either form.
Proposed memory updates:
- known-issues candidate, same class as the T-082->T-084 carrier entries: a contract that changes a function's behavior must name every test file asserting the old behavior; test_local_adapter.py TestFailoverProtocol still asserted static-table failover semantics after failover coverage moved to test_failover.py (resolved here by the task update widening Allowed files).
