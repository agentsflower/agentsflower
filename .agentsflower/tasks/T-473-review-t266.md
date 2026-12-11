# T-473: Review selected-project bounds (review tester)

Role: tester
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-266
Independent check: none
Branch: t-473-review-t266
Worktree: E:/Projects/AgentFlow/worktrees/t-473-review-t266
Resume: none
Verifies: T-266 @ f7737cd220981486b390557f7414822c3d274c77

## Goal

Independently review T-266 artifact f7737cd220981486b390557f7414822c3d274c77 by
checklist in a disposable checkout. Inspect `git show` and the surrounding
`StudioHandler` GET/POST flow; verify the registered/selected-project boundary is
applied before any foreign project filesystem access or mutation, look for
endpoint bypasses and inconsistent exceptions, assess whether the new regression
coverage genuinely discriminates foreign access from registered access, and
confirm the diff stays inside the two Allowed files. Run the Checks in the
checkout and record results.

## Read first

- `.agentsflower/tasks/T-266-selected-project-bounds.md` (contract under test, Result at f7737cd220981486b390557f7414822c3d274c77)
- `.agentsflower/tools/studio.py` (`StudioHandler` do_GET/do_POST, project resolution helpers, enrollment/install endpoints)
- `.agentsflower/tests/test_studio.py` (`TestSelectedProjectBounds` and adjacent origin/host fixtures)

## Allowed files

- `.agentsflower/tasks/.runtime/T-473.evidence/` (evidence output only; name files `T-473.*`)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_studio.py` (in a checkout of f7737cd220981486b390557f7414822c3d274c77)

## Acceptance criteria

- R-01: [review] every project-targeting GET family covered by the goal resolves through the same registered/attached-project boundary before reading project files or state; identify any deliberate endpoint exceptions and why they are safe
- R-02: [review] every project-targeting POST family covered by the goal applies parity before mutation or subprocess side effects; enrollment/install exceptions are explicit, narrow, and cannot be used as a general foreign-project bypass
- R-03: [review] the new tests are discriminating and meaningful: they use live HTTP rather than only internals, cover nonzero foreign GET/POST cases and registered-project success, would fail on the pre-fix parent, and do not merely mirror implementation details
- R-04: [review] only `.agentsflower/tools/studio.py` and `.agentsflower/tests/test_studio.py` changed; the diff has no state, Task File, runtime, remote or deployment side effects; `test_studio.py` is clean at the artifact modulo explicitly identified ambient flakes

## Result

<!-- Result lines: keep `evidence:` last on a line, only claimed paths after it;
     every claimed path must sit inside `.agentsflower/tasks/.runtime/T-473.evidence/`
     and be named `T-473.*`. Never put bare `N/N` tokens on an `evidence:` line. -->
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p test_studio.py` -> pass (207 passed / 0 failed)
Criteria:
- R-01: pass - I read registered/selected as the cockpit-known set returned by find_projects (current repository, explicitly attached projects, and fixed-neighborhood discovered workflow installations). Every project-targeting GET family resolves through resolve_known_project before project file/state reads; deliberate exceptions are /api/projects discovery (no caller-chosen target), the documented empty-project current-repository fallback, static failover status, and fixed current-installation static assets. evidence: .agentsflower/tasks/.runtime/T-473.evidence/T-473.endpoint_audit.txt .agentsflower/tasks/.runtime/T-473.evidence/T-473.boundary_probe.txt
- R-02: pass - every project-targeting POST family applies the same boundary before mutation or subprocess side effects. The deliberate exceptions are /api/project/attach (explicit enrollment; writes only the Studio attachment registry and does not mutate the target) and /api/project/create (explicit authorized install/scaffold); /api/project/update is no longer a foreign-project bypass because it rejects unknown targets before mkdir or subprocess execution. evidence: .agentsflower/tasks/.runtime/T-473.evidence/T-473.endpoint_audit.txt .agentsflower/tasks/.runtime/T-473.evidence/T-473.boundary_probe.txt
- R-03: pass - the new tests use live HTTP against StudioHandler, cover 12 foreign GET families and 18 foreign POST families plus registered read/write success, assert externally visible status/body behavior rather than resolver internals, and a disposable pre-fix parent probe returned 200 where the new foreign tests require 403; minor fixture limitations noted in the audit do not negate that discrimination. evidence: .agentsflower/tasks/.runtime/T-473.evidence/T-473.test_quality_audit.txt .agentsflower/tasks/.runtime/T-473.evidence/T-473.prefix_parent_test.txt .agentsflower/tasks/.runtime/T-473.evidence/T-473.check_test_studio.txt
- R-04: pass - git show names only .agentsflower/tools/studio.py and .agentsflower/tests/test_studio.py, with no state, Task File, runtime, remote or deployment file changes; git diff --check is clean and test_studio.py ran 207 tests OK at the artifact with no ambient flake needing tolerance. evidence: .agentsflower/tasks/.runtime/T-473.evidence/T-473.diff_scope.txt .agentsflower/tasks/.runtime/T-473.evidence/T-473.check_test_studio.txt
New defects (outside the task):
- none found
Cannot verify, needs:
- nothing
Proposed memory updates:
- none
