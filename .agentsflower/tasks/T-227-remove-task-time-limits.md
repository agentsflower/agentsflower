# T-227: Remove mandatory task time limits; user-selected bounded mode

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 9
Depends on: none
Independent check: tester
Branch: t-227-remove-task-time-limits
Worktree: E:/Projects/AgentFlow/worktrees/t-227-remove-task-time-limits
Resume: ac7ca74

## Goal

Per the explicit human directive of 2026-11-11 ("remove task time limits
entirely"), managed AgentsFlower workers must be able to run with no automatic
deadline. Remove the mandatory/default per-attempt wall clock
(`AGENTFLOW_WORKER_TIMEOUT`, default 1200) and the cumulative task-duration cap
(`AGENTFLOW_TASK_TIMEOUT`, default 4h): unlimited becomes the default for every
managed attempt, and a user-selected positive bound stays honored as a
documented opt-in. Do not merely raise the cap. Update regression tests and
documentation so the unlimited default and the bounded opt-in are consistent.

Concrete requirements:

- Default unlimited: with no bound configured, a managed non-manual launch
  persists a documented unlimited encoding in `workerTimeout`/`deadline` (never
  a fabricated bound), `cmd_worker` runs the tool process unbounded
  (`run_logged` timeout `None` path), and `--watchdog` reports and skips
  deadline-less attempts while still stopping an attempt past a recorded
  deadline.
- User-selected bound: a positive `AGENTFLOW_WORKER_TIMEOUT` seconds value
  keeps the per-attempt bound (persisted bound + deadline + in-process kill +
  watchdog enforcement). A positive `AGENTFLOW_TASK_TIMEOUT` keeps the
  cumulative duration cap counted from attempt 1's start (`budget_stop`
  refusal once exhausted; a tighter remainder may still clamp the attempt).
  Document one explicit unlimited spelling per knob (for example
  `0`/`none`/`unlimited`) and make parsing consistent for both.
- Legacy fallback: a runtime record written before `workerTimeout`/`deadline`
  existed still gets the bounded `startedAt + bound` fallback - old records are
  never silently unbounded. Only records this version writes as unlimited are
  skipped by the watchdog.
- Unchanged behavior (regression-cover, do not weaken): the non-time launch
  budgets `AGENTFLOW_MAX_ATTEMPTS`/`AGENTFLOW_MAX_IDENTICAL_FAILURES`/
  `AGENTFLOW_MAX_TOOL_SWITCHES`, machine-capacity claim and lease release,
  `power_guard` idle-sleep hold while a managed worker runs, leftover-process
  and start-identity guards, nested-launch refusal, `--stop`, `--manual`
  semantics, recovery capture, limit detection, and every ordinary
  operation/probe/network timeout (modelProbe, resource_check,
  `AGENTFLOW_VERSION_TIMEOUT`, `run_capture` bounds, `POST_KILL_WAIT`).
- Minimal diff: a sibling task's live draft worktree
  (`E:/Projects/AgentFlow/worktrees/t-225-complete-runtime-and-distribution-repair`)
  holds uncommitted edits to the same files. Keep this change scoped to the
  time-limit machinery and its docs/tests; no unrelated refactor.

## Read first

- `.agentsflower/tools/run_task.py` - `WORKER_TIMEOUT`, `TASK_TIMEOUT`,
  `worker_bound`, `attempt_deadline`, `budget_stop`, `cmd_worker`,
  `cmd_watchdog`, attempt `workerTimeout`/`deadline` persistence, header docs
- `.agentsflower/tests/test_worker_watchdog.py`, `test_run_task.py`,
  `test_launcher_lifecycle.py`, `test_power_guard.py`, `test_conductor.py`
- `.agentsflower/docs/ai-handoff-protocol.md` - Runtime state and Launching
  workers sections
- `GUIDE.md`, `GUIDE.ru.md` - the bounded-worker paragraphs
- `AGENTS.md` - release rules (CHANGELOG/VERSION/decisions)

## Allowed files

- `.agentsflower/tools/run_task.py`
- `.agentsflower/tools/conductor.ps1`
- `.agentsflower/tests/`
- `.agentsflower/docs/ai-handoff-protocol.md`
- `GUIDE.md`
- `GUIDE.ru.md`
- `CHANGELOG.md`
- `.agentsflower/VERSION`
- `.agentsflower/state/decisions.md`
- `AGENTS.md`

## Do not touch

- `.agentsflower/state/tasks.md`, `handoff.md`, `current-step.md`,
  `project-plan.md`
- `.agentsflower/tasks/` - Task Files and `.runtime/` records (the own `##
  Result` section excepted)
- `E:/Projects/AgentFlow/worktrees/t-225-complete-runtime-and-distribution-repair`
  and any other existing worktree
- All other tools, product files, existing installations, remotes, pushes,
  publication and deployment

## Acceptance criteria

- [ ] C-01: Unlimited default proven: with no bound configured a managed
  non-manual launch persists the documented unlimited encoding (no fabricated
  `workerTimeout`/`deadline`), the worker spawns the tool unbounded, and
  `--watchdog` reports and skips deadline-less attempts while still stopping an
  attempt past a recorded deadline. Regression tests cover each branch.
- [ ] C-02: User-selected bound honored: a positive `AGENTFLOW_WORKER_TIMEOUT`
  bounds the attempt end to end, a positive `AGENTFLOW_TASK_TIMEOUT` caps
  cumulative duration from attempt 1 with a `budget_stop` refusal once
  exhausted, and the documented unlimited spellings disable each bound
  consistently. Tests cover bounded mode, unlimited mode, and the spellings.
- [ ] C-03: Legacy fallback preserved: a record without persisted
  `workerTimeout`/`deadline` still resolves the bounded `startedAt + bound`
  fallback; only records written by this version as unlimited are skipped by
  the watchdog. Tests cover both record shapes.
- [ ] C-04: Non-time controls unchanged: attempt/identical-failure/tool-switch
  budgets, capacity claim/lease, power guard, leftover and start-identity
  guards, nested-launch refusal, `--stop`, `--manual`, recovery capture, limit
  detection, and all probe/network/version timeouts behave as before, covered
  by the existing or updated tests.
- [ ] C-05: Documentation consistent: `run_task.py` header, the protocol's
  Runtime state and Launching workers sections, `GUIDE.md` and `GUIDE.ru.md`
  describe the unlimited default, the bounded opt-in and the watchdog behavior
  with no stale "never unbounded" or fixed-default claims. `CHANGELOG.md` entry
  under the pending release, `.agentsflower/VERSION` bumped to 2.18.2 (the
  pending release the blocked T-225 draft also targets; an identical bump
  merges cleanly), and a dated `.agentsflower/state/decisions.md` entry whose
  migration note tells installed projects how to keep a bound if they want one.
- [ ] C-06: Focused bound/watchdog regressions and the full
  `python -m unittest discover -s .agentsflower/tests` suite pass,
  `git diff --check` is clean, and the diff is scoped to the time-limit
  machinery and its documentation.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `python -m unittest discover -s .agentsflower/tests -p "test_worker_watchdog.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"`
- `git diff --check`

## Result
Outcome: completed
Change: 3fc9bba on t-227-remove-task-time-limits
Files:
- .agentsflower/tools/run_task.py - unbounded default for both time knobs
  (`0` documented unlimited spelling), workerTimeout/deadline persist null,
  attempt_unbounded(), watchdog reports+skips unbounded, legacy bounded
  fallback kept
- .agentsflower/tests/test_worker_watchdog.py - bound spellings, null
  persistence, watchdog skip of unbounded, run_logged timeout=None path,
  legacy fallback honored under `0`
- .agentsflower/tests/test_run_task.py - duration cap is opt-in: unset or `0`
  is unlimited
- .agentsflower/docs/ai-handoff-protocol.md - Launching workers items 2/6
- GUIDE.md, GUIDE.ru.md - bounded-worker paragraph
- CHANGELOG.md - 2.18.2 entry
- .agentsflower/VERSION - 2.18.2
- AGENTS.md - template-block "AgentsFlower version:" line to 2.18.2 (the
  parity edit attempt 1 was blocked on; added to Allowed files on re-issue)
- .agentsflower/state/decisions.md - dated entry with migration note
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (655 tests,
  4 skipped; a first run showed 1 transient failure - see Found, not fixed)
- `python -m unittest discover -s .agentsflower/tests -p "test_worker_watchdog.py"` -> pass (18 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_run_task.py"` -> pass (63 passed / 0 failed)
- `git diff --check` -> pass (clean, also on main...HEAD; branch diff scoped
  to the 10 allowed files)
Criteria:
- C-01: pass - launch persists workerTimeout/deadline null; cmd_worker passes
  timeout None to run_logged; watchdog reports+skips unbounded and still
  stops a recorded deadline (test_launch_persists_null_bound_for_an_unbounded_attempt,
  test_worker_passes_no_timeout_to_the_tool_when_unbounded,
  test_watchdog_reports_and_skips_an_unbounded_attempt,
  test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease in
  .agentsflower/tests/test_worker_watchdog.py)
- C-02: pass - positive AGENTFLOW_WORKER_TIMEOUT bounds end to end; positive
  AGENTFLOW_TASK_TIMEOUT caps from attempt 1 with budget_stop refusal and
  remainder clamp; `0` disables each consistently
  (test_worker_bound_is_unbounded_by_default_and_zero_is_the_spelling,
  test_task_timeout_clamps_the_attempt_and_zero_disables_it,
  test_attempt_and_duration_budgets_refuse_new_attempts,
  test_wall_clock_timeout_kills_the_tree_and_records_an_error)
- C-03: pass - records without workerTimeout/deadline still get the bounded
  startedAt + bound fallback even under the `0` spelling; only this-version
  null records are skipped (test_watchdog_legacy_attempt_gets_a_bounded_fallback_deadline)
- C-04: pass - non-time controls untouched and still green in the suite
- C-05: pass - run_task.py header, protocol items 2/6, both GUIDEs, CHANGELOG
  2.18.2 entry, VERSION 2.18.2, AGENTS.md version line 2.18.2, dated
  decisions.md entry with migration note (keep a bound by setting
  AGENTFLOW_WORKER_TIMEOUT / AGENTFLOW_TASK_TIMEOUT); no stale "never
  unbounded" or fixed-default claims in the edited docs
- C-06: pass - focused suites 18+63 green, full suite green, diff --check
  clean, diff scoped to the time-limit machinery and its docs
Found, not fixed:
- test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease flaked
  once ("managed descendant survived the watchdog") on a run executed
  concurrently with test_run_task.py, and once inside a full-suite run; green
  on isolated rerun and in the second verbatim full-suite run. The kill/job
  machinery and the watchdog path are untouched by this diff; same documented
  Windows fixture-orphan flake class (known-issues 2026-10-24/25, T-184). A
  plausible mechanism is alive(child_pid) asserting without a start identity,
  so a pid reused by an unrelated process reads as a surviving descendant.
- runbook/worker-recovery.md still documents the 1200s-era setup and claims
  every running attempt carries workerTimeout/deadline (outside Allowed files).
- RELEASE_NOTES.md mentions the enforced worker wall clock (historical note,
  outside Allowed files).
Proposed memory updates:
- known-issues.md: add the 2026-11-11 observation that
  test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease can
  flake on Windows under suite load (descendant read as alive after the
  watchdog kill); candidate hardening - assert on pid_start identity.
- Carrier-defect class resolved here by contract fix: Allowed files must
  cover every file the contract's goals require touching - a
  .agentsflower/VERSION bump always implies the root AGENTS.md template-block
  version line (test_entry_points_match_installer).
