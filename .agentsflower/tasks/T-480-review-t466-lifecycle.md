# T-480: Review public lifecycle evidence join (review tester)

Role: tester
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-466
Independent check: none - independent reviewer
Verifies: T-466 @ c3230e533e09b5fd65f96691975ec8692903b832

## Goal

Review-only verification of T-466's lifecycle evidence artifact at exact SHA
`c3230e533e09b5fd65f96691975ec8692903b832` in the disposable checkout. Assess scope,
soundness, evidence-map accuracy, discrimination and boundary honesty by checklist.
Do not modify the checked artifact or product state.

The artifact commit intentionally does not carry the T-466 Result. Read the current
main Task File `E:/Projects/AgentFlow/code/.agentsflower/tasks/T-466-e2e-lifecycle-user-path.md`
for the claims under test; the copy in the artifact checkout is contract text only.
Report `fail` only for a concrete contradiction you can cite, or `partial` with the
specific gap.

## Read first

- `.agentsflower/tasks/T-466-e2e-lifecycle-user-path.md` (contract under test; Result is in the main folder)
- `.agentsflower/tests/test_e2e_lifecycle.py` (artifact under review)
- `.agentsflower/tests/test_scenarios.py`, `.agentsflower/tests/test_done_gate.py`, `.agentsflower/tests/test_accept.py`, `.agentsflower/tests/test_studio.py`, `.agentsflower/tests/test_route.py`, `.agentsflower/tests/test_endcheck.py` (pre-existing evidence inventory)

## Allowed files

- `.agentsflower/tasks/.runtime/T-480.evidence/` (evidence output only; name files `T-480.*`)

## Do not touch

- Git refs, worktrees, branches, product/source files, Task Files other than this task's own Result, state files, ledger rows, remotes, pushes, deployment. Review is read-only except for `T-480.evidence` and this task's Result.

## Acceptance criteria

- [ ] R-01: [review] the exact commit changes only `.agentsflower/tests/test_e2e_lifecycle.py`; the diff has no product, state, Task File, runtime, remote or deployment side effects and matches the single Allowed file.
- [ ] R-02: [review] the Result's inventory of existing downstream lifecycle/gate/acceptance evidence is accurate: cited tests exist and prove the claimed segments, and the remaining front join was genuinely absent before this artifact.
- [ ] R-03: [review] the Studio inception coverage is discriminating: it uses loopback public HTTP APIs in a disposable attached project, proves exactly one parseable Task File and ledger readiness through public gate inspection, and does not count direct fixture file writes as the Studio step.
- [ ] R-04: [review] the route/admission coverage is discriminating and meaningful: public `route.py` and `run_task.py` subprocesses are joined to the Studio-produced contract; missing and stale requirements-hash assessments are negative cases; the admitted case validates persisted binding metadata rather than merely observing process exit.
- [ ] R-05: [review] simulated TypeSafe/Jev and devin boundaries are explicit and never represented as live-provider evidence; the artifact adds only missing-link coverage, defect/boundary/seed statements are supported, and scoped unittest plus `git diff --check` are clean in the exact-SHA checkout modulo precisely identified environmental flakes.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_e2e_lifecycle.py` - R-03, R-04, R-05
- `git diff --check` - R-01, R-05

## Result

<!-- Result lines: keep `evidence:` last on a line, only claimed paths after it;
     every claimed path must sit inside `.agentsflower/tasks/.runtime/T-480.evidence/`
     and be named `T-480.*`. Never put bare `N/N` tokens on an `evidence:` line. -->
Outcome: completed
Verdict: partial
Checks:
- `python -m unittest discover -s .agentsflower/tests -p test_e2e_lifecycle.py` -> pass (2 passed / 0 failed)
- `git diff --check` -> pass (no whitespace errors)
Criteria:
- R-01: pass - the disposable checkout is detached at the exact verified commit c3230e533e09b5fd65f96691975ec8692903b832 with parent 86258742a00d1d356db25c1d4efc4fb9339548e8; its name-status/stat/name-only diff adds only the single Allowed test file, with no product, state, Task File, runtime, remote or deployment content, and the checkout stayed clean evidence: .agentsflower/tasks/.runtime/T-480.evidence/T-480.commit-scope.txt
- R-02: pass - the cited downstream scenario, done-gate and acceptance tests exist and prove the claimed launch/verify/binding/acceptance segments; pre-existing Studio/route/run_task coverage stops short of the joined Studio-produced contract -> public route.py CLI -> launch-admission path evidence: .agentsflower/tasks/.runtime/T-480.evidence/T-480.inventory-review.txt
- R-03: partial - loopback public HTTP APIs in a disposable attached project, exactly one produced parseable Task File, and the no-direct-write Studio step are present; reading 'through public gate inspection' strictly, ledger readiness is asserted only by direct tasks.md substring reads rather than through a public gate/preflight/ledger interface, and a probe shows `gate.py task` succeeds with no ledger file and exposes no ledger/status field evidence: .agentsflower/tasks/.runtime/T-480.evidence/T-480.artifact-review.txt .agentsflower/tasks/.runtime/T-480.evidence/T-480.gate-task-ledger-probe.txt
- R-04: pass - public route.py and run_task.py subprocesses are joined to the Studio-produced contract; missing and stale requirements-hash assessments refuse before attempts, and the admitted case validates persisted source/hash/request/admitted-identity/deviation metadata plus resourceCheck rather than mere process exit evidence: .agentsflower/tasks/.runtime/T-480.evidence/T-480.artifact-review.txt .agentsflower/tasks/.runtime/T-480.evidence/T-480.check-unittest.txt
- R-05: pass - TypeSafe/Jev and devin are explicitly local simulations with no live-provider claim; defect/boundary/seed statements are supported, including the POSIX backslash Worktree seed, and scoped unittest plus git diff hygiene are clean in the exact-SHA checkout evidence: .agentsflower/tasks/.runtime/T-480.evidence/T-480.artifact-review.txt .agentsflower/tasks/.runtime/T-480.evidence/T-480.check-unittest.txt .agentsflower/tasks/.runtime/T-480.evidence/T-480.check-git-diff-check.txt
New defects (outside the task):
- none observed
Cannot verify, needs:
- none
Proposed memory updates:
- none
