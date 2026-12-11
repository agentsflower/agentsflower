# T-472: Verify selected-project bounds (functional tester)

Role: tester
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-266
Independent check: none
Branch: t-472-verify-t266-functional
Worktree: E:/Projects/AgentFlow/worktrees/t-472-verify-t266-functional
Resume: none
Verifies: T-266 @ f7737cd220981486b390557f7414822c3d274c77

## Goal

Independently verify T-266 artifact f7737cd220981486b390557f7414822c3d274c77 in
a disposable checkout: Studio GET and POST handlers must refuse foreign-project
access before reading or mutating foreign project files, while registered/attached
projects keep working. Build a focused live-HTTP driver and fixture projects; do
not merely re-run the developer's test methods. Independently exercise a small
high-risk representative set rather than reconstructing the whole endpoint matrix:
the developer-checked regression suite remains part of the evidence for breadth.
Then run the Checks in the artifact checkout. Discrimination against the pre-fix
implementation is the review tester's separate scope; this task proves artifact
behavior directly.

## Read first

- `.agentsflower/tasks/T-266-selected-project-bounds.md` (contract under test, Result at f7737cd220981486b390557f7414822c3d274c77)
- `.agentsflower/tools/studio.py` (`StudioHandler` project resolution and GET/POST flows)
- `.agentsflower/tests/test_studio.py` (`TestSelectedProjectBounds` and adjacent origin/host fixtures)

## Allowed files

- `.agentsflower/tasks/.runtime/T-472.evidence/` (evidence output only; name files `T-472.*`)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_studio.py` (in a checkout of f7737cd220981486b390557f7414822c3d274c77)

## Acceptance criteria

- V-01: [functional] at the artifact, the independent live-HTTP driver proves foreign-project GET is refused with 403 before file/content disclosure for at least `/api/file/read`, `/api/project/tree`, and `/api/tasks`; no foreign secret fixture content leaks in any response
- V-02: [functional] the driver proves foreign-target POST is refused with the same strictness before mutation for at least `/api/project/update`, `/api/chat`, and `/api/task/create` (or a closely equivalent task-write endpoint if one of these is not externally constructible); it verifies no foreign fixture file or state changed and documents any explicit enrollment/install exception separately
- V-03: [functional] registered/attached in-scope project reads and writes still succeed through the same live server: at least a task/status read, a file read with expected content, and one benign authorized write or mocked update
- V-04: [functional] `test_studio.py` passes at the artifact; record pass/fail counts and identify ambient flakes separately rather than hiding them

## Result

<!-- Result lines: keep `evidence:` last on a line, only claimed paths after it;
     every claimed path must sit inside `.agentsflower/tasks/.runtime/T-472.evidence/`
     and be named `T-472.*`. Never put bare `N/N` tokens on an `evidence:` line. -->

Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p test_studio.py` -> pass (207 passed / 0 failed)
Criteria:
- V-01: pass - the independent live-HTTP driver, rerun against the detached artifact, proved foreign GETs for `/api/file/read`, `/api/project/tree`, and `/api/tasks` each returned 403 with `ok=false`; response bodies contained only the unknown/unregistered-project error, no foreign file or task canary appeared, and foreign fixture snapshots stayed unchanged evidence: .agentsflower/tasks/.runtime/T-472.evidence/T-472.live_driver.json .agentsflower/tasks/.runtime/T-472.evidence/T-472.live_driver.log
- V-02: pass - foreign-target POSTs for `/api/project/update` with `authorized=true`, `/api/chat` with `persist=true`, and `/api/task/create` with `synthesis_approved=true` each returned 403 with `ok=false`; fixture files/state stayed byte-identical, no foreign T-999 task file appeared, and the chat execution spy stayed uncalled. The driver documents `/api/project/create` as the explicit enrollment/install exception and does not treat it as the tested update path evidence: .agentsflower/tasks/.runtime/T-472.evidence/T-472.live_driver.json .agentsflower/tasks/.runtime/T-472.evidence/T-472.live_driver.log
- V-03: pass - through the same live server the temporarily attached fixture was listed, `/api/status` and `/api/tasks` succeeded with fixture task T-901 visible, `/api/file/read` returned the expected benign content exactly, and `/api/research/create` returned 200 and created research-001 in the registered fixture evidence: .agentsflower/tasks/.runtime/T-472.evidence/T-472.live_driver.json .agentsflower/tasks/.runtime/T-472.evidence/T-472.live_driver.log
- V-04: pass - the verbatim unittest command ran in the detached artifact checkout at f7737cd220981486b390557f7414822c3d274c77 and exited 0 after 207 tests with OK; no ambient flake observed, and the artifact checkout git status had no file entries afterwards evidence: .agentsflower/tasks/.runtime/T-472.evidence/T-472.test_studio.txt .agentsflower/tasks/.runtime/T-472.evidence/T-472.environment.txt
New defects (outside the task):
- none observed
Cannot verify, needs:
- none
Proposed memory updates:
- none
