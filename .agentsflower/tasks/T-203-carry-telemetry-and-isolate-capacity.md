# T-203: Carry telemetry chain and isolate capacity tests

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Backup Tool: devin
Backup Model: swe-2-max, effort=max
Routing exception: Human authorized an auditable worker launch on Devin swe-2-high/max on 2026-11-03; this authorizes worker admission only.
Stage: 8
Depends on: none
Independent check: tester
Branch: t-203-carry-telemetry-and-isolate-capacity
Worktree: E:/Projects/AgentFlow/worktrees/t-203-carry-telemetry-and-isolate-capacity
Resume: none

## Goal

Carry the implemented T-195 telemetry/docs chain from `417c0b9` with accurate
scope and isolate the five capacity-probe tests from ambient
`project-models.json` state. Preserve strict-routing behavior and make the
full suite deterministic in the current main environment.

## Read first

- `.agentsflower/tasks/T-195-routing-telemetry-and-docs.md`
- `.agentsflower/tasks/T-202-isolate-capacity-tests.md`
- `.agentsflower/tests/test_studio.py`
- `.agentsflower/tools/studio.py`
- `.agentsflower/tools/route_report.py`

## Allowed files

- `.agentsflower/tools/route_report.py`
- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_route_report.py`
- `.agentsflower/tests/test_studio.py`
- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/roles/tool-routing.md`
- `GUIDE.md`
- `GUIDE.ru.md`

## Do not touch

- `.agentsflower/tools/route.py`
- `.agentsflower/tools/run_task.py`
- `.agentsflower/tools/tick.py`
- `.agentsflower/tools/dispatch.py`
- `.agentsflower/state/`
- `.agentsflower/tasks/`
- release metadata, external repositories, push, tags, deployment

## Setup

Start from or cherry-pick `417c0b9`; preserve the telemetry/docs implementation
and edit only the capacity-test isolation needed for deterministic checks.

## Port

PORT=8927

## Acceptance criteria

- [ ] C-01: T-195 telemetry/docs implementation is preserved.
- [ ] C-02: The five capacity probe tests pass with disabled ambient project-model state.
- [ ] C-03: Full unittest suite passes in the current main environment.
- [ ] C-04: Worktree is clean and all changed files are in scope.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_route_report.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result

Outcome: completed
Change: fde6099 on t-203-carry-telemetry-and-isolate-capacity
Files:
- .agentsflower/tools/route_report.py - carried byte-identical from 417c0b9: route_telemetry() splits real Jev request ids from admissions/human exceptions; summarize()/aggregate() surface assessments/jevCalls/jevRequestIds/jevBypassed; CLI prints the Jev-calls line
- .agentsflower/tools/studio.py - carried byte-identical from 417c0b9: _extract_task_runtime_telemetry reuses route_telemetry; analytics costs expose jev fields per task and as N/A-honest totals; task synthesis no longer writes a fabricated `Routing exception:` header
- .agentsflower/tests/test_route_report.py - carried byte-identical from 417c0b9: offline T-056-style real-request and T-057-style exception-only fixtures
- .agentsflower/tests/test_studio.py - carried 417c0b9 telemetry tests, plus _pin_repo_project_state(): StudioApiCase.setUp redirects studio._project_state_dir(REPO_ROOT) to a seeded temp state dir (all probe platforms enabled) so ambient git-ignored project-models.json flags cannot leak into tests; the four subclass setUps call super().setUp()
- .agentsflower/docs/ai-handoff-protocol.md - carried byte-identical from 417c0b9 (a `Routing exception:` line is explanatory only, never launch evidence)
- .agentsflower/roles/tool-routing.md - carried byte-identical from 417c0b9
- GUIDE.md - carried byte-identical from 417c0b9
- GUIDE.ru.md - carried byte-identical from 417c0b9
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (124 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_route_report.py"` -> pass (15 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> pass (644 passed / 0 failed, 4 skipped)
- `git diff --check` -> pass
Criteria:
- C-01: pass - `git diff 417c0b9..HEAD` is empty for the seven carried files and purely additive (+39) for test_studio.py (evidence: .agentsflower/tools/route_report.py .agentsflower/tools/studio.py .agentsflower/tests/test_route_report.py .agentsflower/docs/ai-handoff-protocol.md .agentsflower/roles/tool-routing.md GUIDE.md GUIDE.ru.md); focused telemetry tests pass (test_route_report.py 15/15, test_studio.py 124/124)
- C-02: pass - with a disabled ambient state file present in the worktree (claude/codex/ollama enabled:false, mirroring the real main repo file), the five tests fail on the pre-change base and pass after the isolation - the _pin_repo_project_state helper and StudioApiCase.setUp redirect studio._project_state_dir(REPO_ROOT) to a seeded temp state dir (evidence: .agentsflower/tests/test_studio.py)
- C-03: pass - full suite 644 tests OK, 4 skipped, run in the worktree with the disabled ambient state file present; first attempt hit the documented Windows orphan-fixture-process flake in test_scenarios.test_scenario_quota_limit_recovery_simulated (not in this diff; passed isolated and on rerun)
- C-04: pass - `git status --porcelain` empty, one commit fde6099, `git diff main...HEAD` names exactly the eight Allowed files
Found, not fixed:
- First full-suite attempt failed once on test_scenarios.test_scenario_quota_limit_recovery_simulated: "managed processes of the previous worker still run (63240)" - the documented orphan-fixture-process flake class (known-issues 2026-10-24/2026-10-26), unrelated to this change; the orphan PID was already gone and both the isolated test and the rerun suite pass.
- Ambient git-ignored worktree state file .agentsflower/state/project-models.json (claude/codex/ollama disabled) was left in place - it is untracked local state and now proves the suite's determinism; remove freely.
- T-195's open disclosures stand unchanged: .agentsflower/docs/typesafe.md still calls the `Routing exception:` header an override, tasks/_template.md still documents it, and route.py still admits on the header line - all outside this task's Allowed files (T-194 scope).
Proposed memory updates:
- known-issues.md: mark the 2026-10-25 entry "test_studio suite couples to ambient repo state (.agentsflower/state/project-models.json)" resolved by T-203 at fde6099 - repo-root project state is pinned to a seeded temp dir in StudioApiCase.setUp.
