# T-205: Carry telemetry and capacity isolation with exact gate evidence

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Backup Tool: devin
Backup Model: swe-2-max, effort=max
Routing exception: Human authorized an auditable worker launch on Devin swe-2-high/max on 2026-11-03; worker admission only.
Stage: 8
Depends on: none
Independent check: tester
Branch: t-205-carry-telemetry-capacity-fix
Worktree: E:/Projects/AgentFlow/worktrees/t-205-carry-telemetry-capacity-fix
Resume: none

## Goal

Carry exact commit `fde6099` with telemetry and ambient capacity-test isolation
unchanged, and provide concise gate-compatible evidence using only full paths
from Allowed files.

## Read first

- `.agentsflower/tasks/T-203-carry-telemetry-and-isolate-capacity.md`
- `.agentsflower/tests/test_studio.py`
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

- `.agentsflower/state/`
- `.agentsflower/tasks/`
- all other source files, release metadata, external repositories, push, tags, deployment

## Setup

Start from or cherry-pick `fde6099`; no product edits are required. Every
Result evidence path must be one exact full Allowed file path.

## Port

PORT=8927

## Acceptance criteria

- [ ] C-01: Exact telemetry and capacity-isolation implementation is preserved.
- [ ] C-02: Full suite passes with ambient disabled project-model state.
- [ ] C-03: Worktree is clean and evidence is gate-compatible.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_route_report.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result

Outcome: completed
Change: cc9e3f0cbb46916b2563235741096678f3c7429d on t-205-carry-telemetry-capacity-fix
Files:
- .agentsflower/tools/route_report.py - carried byte-identical from fde6099: route_telemetry() splits real Jev request ids from admissions and human exceptions; summarize()/aggregate() surface assessments/jevCalls/jevRequestIds/jevBypassed; CLI prints the Jev-calls line
- .agentsflower/tools/studio.py - carried byte-identical from fde6099: _extract_task_runtime_telemetry reuses route_telemetry; analytics costs expose jev fields per task and as N/A-honest totals; task synthesis writes no fabricated `Routing exception:` header
- .agentsflower/tests/test_route_report.py - carried byte-identical from fde6099: offline real-request and exception-only fixtures
- .agentsflower/tests/test_studio.py - carried byte-identical from fde6099: _pin_repo_project_state redirects studio._project_state_dir(REPO_ROOT) to a seeded temp state dir via StudioApiCase.setUp; four subclass setUps call super().setUp()
- .agentsflower/docs/ai-handoff-protocol.md - carried byte-identical from fde6099 (a `Routing exception:` line is explanatory only, never launch evidence)
- .agentsflower/roles/tool-routing.md - carried byte-identical from fde6099
- GUIDE.md - carried byte-identical from fde6099
- GUIDE.ru.md - carried byte-identical from fde6099
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` -> pass (124 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_route_report.py"` -> pass (15 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> pass (644 passed / 0 failed, 4 skipped)
- `git diff --check` -> pass
Criteria:
- C-01: pass - `git diff fde6099 HEAD` is empty, so the carried tree is identical; telemetry split and capacity-test isolation are preserved unchanged (evidence: .agentsflower/tools/route_report.py .agentsflower/tools/studio.py .agentsflower/tests/test_route_report.py .agentsflower/tests/test_studio.py .agentsflower/docs/ai-handoff-protocol.md .agentsflower/roles/tool-routing.md GUIDE.md GUIDE.ru.md)
- C-02: pass - full suite 644 tests OK, 4 skipped, run in the worktree with a disabled ambient project-model state file present (claude/codex/ollama enabled:false, mirroring the real main repo file); repo-root pinning is implemented in .agentsflower/tests/test_studio.py
- C-03: pass - `git status --porcelain` empty, one commit cc9e3f0cbb46916b2563235741096678f3c7429d, `git diff 1d94e7f...HEAD` names exactly the eight Allowed files and every evidence path above is a full Allowed file path
Found, not fixed:
- T-195's open disclosures stand unchanged: the typesafe doc still calls the `Routing exception:` header an override, the task template still documents it, and route.py still admits on the header line - all outside this task's Allowed files.
- The ambient git-ignored disabled project-model state file was left in place in the worktree as untracked local state proving suite determinism; remove freely.
Proposed memory updates:
- none

