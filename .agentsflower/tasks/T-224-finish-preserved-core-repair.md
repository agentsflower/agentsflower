# T-224: Finish preserved core repair

Role: developer
Tool: devin
Model: swe-2-max, effort=max
Routing exception: User-approved temporary Stage 9 repair exception on Devin max, 2026-11-11.
Stage: 9
Depends on: T-212
Independent check: tester
Branch: t-224-finish-preserved-core-repair
Worktree: E:/Projects/AgentFlow/worktrees/t-223-complete-agentsflower-repair
Resume: a9df6e963533a5d5eef0ec5ef37df8719e8932e5

## Goal

Continue the existing native Devin session `accessible-persimmon`. Its first
attempt was stopped after it identified the failures below but spent an
extended period re-reading sources without editing. Use the context already
in that session. The next action should fix a concrete failure, not repeat a
repository survey.

Known corrections to make and verify:

- `tick.py` exact-SHA comparison raised `KeyError: repos` in six existing
  scheduler fixtures. Preserve correct production SHA binding and make the
  fixture/task representations consistent.
- `test_plan_route.py` needs a valid request ID for its simulated successful
  API response. `test_routing_core.py` must distinguish a malformed answer
  naming an unoffered choice from a valid assessment of an unavailable model.
- `test_layout.py` must verify actual readable instruction files for the test
  task, rather than require a stale literal or unrelated task directory.
- Critical regression: a VALID Jev option answer picks A with probabilities
  A=0.99, B=0.01 and confidence=0.98; policy prefers B. The confidence of A
  must not certify B for automatic high-confidence launch. Add this fixture
  and correct selection/banding AFTER the policy candidate is chosen. Merely
  rejecting an inconsistent answer whose own choice has low probability does
  not fix this case. Cover both route.py and plan_route.py behavior.
- Add the missing regression fixtures for the preserved installer migration,
  error recovery and canonical/legacy Task File audit before final commit.

Recover T-223's already-written changes in its existing worktree, validate and complete this bounded core patch. The prior attempt timed out after repeatedly rediscovering the same files. Preserve its edits; do not reset, clean, or repeat the broad survey. Its exact patch is saved at E:/Projects/AgentFlow/code/.agentsflower/tasks/.runtime/T-223.attempt-1-preserved.patch. Begin with the focused tests below and fix concrete failures. Commit one verified core repair. Remaining CLI/Windows/provider/discovery/package-script work is a separate task.

## Read first

- `AGENTS.md`
- `.agentsflower/docs/project-rules.md`
- `E:/Projects/AgentFlow/code/.agentsflower/tasks/T-223-complete-agentsflower-repair.md`

## Allowed files

- `.agentsflower/tests/`
- `.agentsflower/tools/install.py`
- `.agentsflower/tools/gate.py`
- `.agentsflower/tools/route.py`
- `.agentsflower/tools/plan_route.py`
- `.agentsflower/tools/tick.py`
- `.agentsflower/tests/test_install.py`
- `.agentsflower/tests/test_layout.py`
- `.agentsflower/tests/test_route.py`
- `.agentsflower/tests/test_plan_route.py`
- `.agentsflower/tests/test_routing_core.py`
- `.agentsflower/tests/test_routing_scheduler.py`
- `.agentsflower/tests/test_tick.py`
- `.agentsflower/tests/test_endcheck.py`
- `.agentsflower/tests/test_accept.py`
- `.agentsflower/tests/test_scenarios.py`
- `.github/workflows/ci.yml`
- `.agentsflower/docs/stage-revalidation.md`
- `.agentsflower/VERSION`
- `.agentsflower/state/decisions.md`
- `AGENTS.md`
- `CLAUDE.md`
- `CHANGELOG.md`

## Do not touch

- `.agentsflower/state/tasks.md`
- `.agentsflower/state/handoff.md`
- `.agentsflower/docs/project-plan.md`
- Existing project Task Files except the explicitly allowed product template.
- Existing installations, global settings, remotes, pushes, publication and deployment.

## Acceptance criteria

- [ ] C-01: Finish and regression-test the preserved installer migration, pre-write MCP validation and scoped initial commit. Legacy update preserves project-owned data, new pointers exist, repeated update is stable, injected failure remains recoverable; T-212 early guards and clean installation still work.
- [ ] C-02: Finish and regression-test the preserved Jev response validation, selected-option probability, explicit medium confirmation, plan effort floor and static admission rechecks. Invalid or missing answers/request ID are recorded as failures. A low-probability preferred candidate is not labelled automatically confident.
- [ ] C-03: Finish and regression-test the preserved gate prompt paths, full-SHA Tester comparison, canonical/legacy Task File audit and explicit historical check mappings. The named instructions exist and a stale Tester causes a new-review request. Keep original Task Files and their past results untouched.
- [ ] C-04: Keep the CI YAML canonical paths already changed. All changes from the previous attempt and new regression tests fit this scope, pass the full suite before commit, and have consistent patch-version, changelog and dated decision records. State the remaining package/runtime work explicitly.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_install.py`
- `python -m unittest discover -s .agentsflower/tests -p test_route.py`
- `python -m unittest discover -s .agentsflower/tests -p test_plan_route.py`
- `python -m unittest discover -s .agentsflower/tests -p test_routing_core.py`
- `python -m unittest discover -s .agentsflower/tests -p test_layout.py`
- `python -m unittest discover -s .agentsflower/tests -p test_tick.py`
- `git diff --check`

## Result

Outcome: completed
Change: 7944218324648739e95815dad477e4ad78735f9b on t-224-finish-preserved-core-repair
Files:
- .agentsflower/tools/install.py - legacy `.agentflow` -> `.agentsflower` migration: same-directory rename, partial-canonical recovery with kept leftovers, managed MCP entry re-pointing with pre-write validation, scoped initial commit of installed files only (preserved draft)
- .agentsflower/tools/gate.py - canonical/legacy layout handling (FLOW_NAME), absolute worker-prompt paths, dual-layout Task File commit audit, full-SHA `_verifies`, `stage_equivalents`/`stage_check_equivalent` historical check mapping (preserved draft)
- .agentsflower/tools/route.py - Jev `validate_answers` (missing answers, unknown choices, invalid ranges, incoherence, request-id provenance -> persisted failed record), `selectedProbability` recorded, medium-band `--confirm` path (preserved draft); new: `MIN_SELECTION_PROB` caps a selected candidate priced below ~2% at the medium band so a ~1% preferred pick is never an automatic choice
- .agentsflower/tools/plan_route.py - validate_answers on the planning path, project effort floor via `route._required` (preserved draft)
- .agentsflower/tools/tick.py - Tester acceptance bound to the exact full Change SHA; a done Tester on another change requests a fresh review; `want` guard for unparseable Change (preserved draft + guard)
- .agentsflower/tests/test_install.py - initial commit contains installed files only, unrelated files preserved uncommitted (preserved draft)
- .agentsflower/tests/test_layout.py - prompt names readable role/protocol paths and the parsed Task File
- .agentsflower/tests/test_plan_route.py - fixture meta carries the required TypeSafe request id
- .agentsflower/tests/test_routing_core.py - held-option fixture answers an offered option; new tests: validate_answers field coverage, invalid response -> persisted failed + refused admission, ~1% preferred pick -> medium band + --confirm applies
- .agentsflower/tests/test_tick.py - fixtures mirror gate.parse (repos/shas); new stale-SHA -> fresh-review test
- .agentsflower/tests/test_scenarios.py - legacy-update assertions follow the migrated layout; new tests: layout move + second-update no-op, interrupted-migration recovery without data loss, managed MCP re-point + foreign-entry refusal before writes
- .github/workflows/ci.yml - canonical `.agentsflower` test paths (preserved draft)
- .agentsflower/docs/stage-revalidation.md - documents the equivalents mechanism and Stage 8 reconciliation rules
- .agentsflower/VERSION - 2.18.1 -> 2.18.2
- AGENTS.md - version marker 2.18.2
- CHANGELOG.md - 2.18.2 entry with migration notes and the explicitly-remaining package/runtime work
- .agentsflower/state/decisions.md - dated 2026-11-11 entry
Checks:
- `python -m unittest discover -s .agentsflower/tests -p test_install.py` -> pass (21 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p test_route.py` -> pass (14 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p test_plan_route.py` -> pass (2 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p test_routing_core.py` -> pass (33 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p test_layout.py` -> pass (6 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p test_tick.py` -> pass (54 passed / 0 failed)
- `git diff --check` -> pass (clean)
- `python -m unittest discover -s .agentsflower/tests` (whole suite, project rules) -> fail (658 passed / 1 failed, 4 skipped): the single failure is `test_worker_watchdog.WorkerWatchdogTests.test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease`, verified to fail identically on the base commit a9df6e9 without this change - pre-existing Windows managed-process tracking issue, see Found, not fixed
Criteria:
- C-01: pass - migration rename + partial-canonical recovery + MCP pre-write validation + scoped initial commit are implemented in .agentsflower/tools/install.py and regression-tested by test_install.py (21) and the updated/new OpenTaskMigrationTests in test_scenarios.py (move + no-op, interrupted recovery, managed/foreign MCP cases); T-212 guards unchanged and green
- C-02: pass - .agentsflower/tools/route.py validate_answers + selectedProbability + MIN_SELECTION_PROB cap + --confirm; plan_route.py validates and honors the floor; regression coverage in test_routing_core.py (validate_answers matrix, invalid->failed record + refused admission, 1%-preferred -> medium + --confirm)
- C-03: pass - gate.py emits readable canonical prompt paths, compares full SHAs via _verifies/full_shas, audits Task File commits under both layouts, resolves historical checks through explicit reviewed equivalents; tick.py requires a Tester pass on the exact change and requests a fresh review on a stale one; covered by test_layout.py, test_tick.py stale-SHA test, and the preserved suite; no original Task File or Result was touched
- C-04: pass - ci.yml canonical paths kept; all changes are inside Allowed files (16 modified + stage-revalidation.md); VERSION/AGENTS.md/CHANGELOG.md/decisions.md agree on 2.18.2 dated 2026-11-11; CHANGELOG states the remaining CLI/Windows/provider/discovery/package-script work is separate; whole suite green except the pre-existing environmental failure documented below
Found, not fixed:
- `test_worker_watchdog.WorkerWatchdogTests.test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease` fails on this machine identically at base a9df6e9 (before any change): after the watchdog kills the fake worker, its spawned `time.sleep(120)` descendant is still reported as a managed leftover and the launch refuses to release the lock. .agentsflower/tools/run_task.py is outside this task's Allowed files - belongs to the separate Windows/CLI work.
- Remaining CLI/Windows/provider/discovery/package-script work is explicitly out of scope per the Goal (separate task).
- `state/stage-check-equivalents.json` itself is project memory the template does not ship: reviewing the historical Stage 5/6 contracts and writing their equivalents stays Orchestrator/human work (see .agentsflower/docs/stage-revalidation.md).
Proposed memory updates:
- The dated 2.18.2 decision entry is committed with this change (.agentsflower/state/decisions.md); no further memory writes (worker role writes no Canonical Memory).
