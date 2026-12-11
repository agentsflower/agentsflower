# T-485: Review lifecycle public-ledger evidence repair (review tester)

Role: tester
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-483
Independent check: none - independent reviewer
Verifies: T-483 @ fb1aa15557cef9696705110422c144aeb50994ac

## Goal

Review-only verification of T-483's lifecycle evidence repair artifact at exact SHA
`fb1aa15557cef9696705110422c144aeb50994ac` in the disposable checkout. Assess scope,
soundness, evidence-map accuracy, discrimination, narrowness of the T-480 R-03 repair
and boundary honesty by checklist. Do not modify the checked artifact or product state.

The artifact commit intentionally does not carry the T-483 Result. Read the current
main Task File `E:/Projects/AgentFlow/code/.agentsflower/tasks/T-483-lifecycle-public-ledger-evidence.md`
for the claims under test; the copy in the artifact checkout is contract text only.
Report `fail` only for a concrete contradiction you can cite, or `partial` with the
specific gap.

## Read first

- `.agentsflower/tasks/T-483-lifecycle-public-ledger-evidence.md` (contract under test; Result is in the main folder)
- `.agentsflower/tasks/T-480-review-t466-lifecycle.md` (R-03 partial finding being repaired)
- `.agentsflower/tests/test_e2e_lifecycle.py` (artifact under review)
- `.agentsflower/tests/test_scenarios.py`, `.agentsflower/tests/test_done_gate.py`, `.agentsflower/tests/test_accept.py`, `.agentsflower/tests/test_studio.py`, `.agentsflower/tests/test_route.py`, `.agentsflower/tests/test_endcheck.py` (pre-existing evidence inventory)
- `.agentsflower/tools/ledger.py`, `.agentsflower/tools/gate.py`, `.agentsflower/tools/route.py`, `.agentsflower/tools/run_task.py` (public interfaces)

## Allowed files

- `.agentsflower/tasks/.runtime/T-485.evidence/` (evidence output only; name files `T-485.*`)

## Do not touch

- Git refs, worktrees, branches, product/source files, Task Files other than this task's own Result, state files, ledger rows, remotes, pushes, deployment. Review is read-only except for `T-485.evidence` and this task's Result.

## Acceptance criteria

- [ ] R-01: [review] the exact commit is inspectable; its incremental diff changes only `.agentsflower/tests/test_e2e_lifecycle.py`, the combined resumed branch contribution remains test-only, and no product, state, Task File, runtime, remote or deployment side effect hides in the artifact.
- [ ] R-02: [review] the Result's inventory of existing downstream lifecycle/gate/acceptance evidence is accurate: cited tests exist and prove the claimed segments, and the remaining live-provider/external-boundary gaps are stated rather than hidden.
- [ ] R-03: [review] the repaired Studio inception coverage is discriminating: it uses loopback public HTTP APIs in a disposable attached project, proves exactly one parseable Task File through public gate inspection, and proves ledger readiness through a real public ledger/preflight interface subprocess with exactly-one-row and row-bound status parsing; direct file reads are fixture setup or internal cross-checks only.
- [ ] R-04: [review] the route/admission coverage is discriminating and meaningful: public `route.py` and `run_task.py` subprocesses are joined to the Studio-produced contract; missing and stale requirements-hash assessments are negative cases; the admitted case validates persisted binding metadata rather than merely observing process exit.
- [ ] R-05: [review] the repair is narrow and honest: it does not broaden into a T-466 rewrite or product patch, TypeSafe/Jev and devin are explicit simulations, defect/boundary/seed statements are supported, and scoped unittest plus `git diff --check` are clean in the exact-SHA checkout modulo precisely identified environmental flakes.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_e2e_lifecycle.py` - R-03, R-04, R-05
- `git diff --check` - R-01, R-05

## Result

Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p test_e2e_lifecycle.py` -> pass (2 passed / 0 failed)
- `git diff --check` -> pass (no whitespace errors)
Criteria:
- R-01: pass - the disposable checkout is detached at exact commit fb1aa15557cef9696705110422c144aeb50994ac and stayed clean; the incremental commit modifies only the Allowed lifecycle test file, and the combined resumed branch contribution from merge-base 86258742a00d1d356db25c1d4efc4fb9339548e8 adds only that test file, with no product, state, Task File, runtime, remote or deployment content in the artifact diff evidence: .agentsflower/tasks/.runtime/T-485.evidence/T-485.commit-scope.txt .agentsflower/tasks/.runtime/T-485.evidence/T-485.incremental-diff.txt
- R-02: pass - every downstream scenario, done-gate and acceptance test cited in the T-483 Result exists and covers the claimed launch, verify-binding, exact-SHA tester, integrated acceptance, ordering and refusal segments; pre-existing Studio/route coverage stopped at direct or hand-written assessment checks and did not already join a Studio-produced contract through public route.py to public run_task.py admission, while the live TypeSafe/Jev and real devin provider gaps are explicitly stated rather than hidden evidence: .agentsflower/tasks/.runtime/T-485.evidence/T-485.inventory-review.txt
- R-03: pass - the Studio test uses real loopback HTTP POSTs in a disposable attached project, requires one Studio-created Task File, proves parseability through public gate.py task output, and now proves ledger readiness through a real ledger.py show subprocess requiring exactly one row, splitting row cells into ledger columns, checking the row ID and asserting only that row's Status cell is ready; remaining direct file access is fixture setup, mutation-probe restoration, or internal cross-check rather than the ledger-readiness evidence evidence: .agentsflower/tasks/.runtime/T-485.evidence/T-485.artifact-review.txt .agentsflower/tasks/.runtime/T-485.evidence/T-485.check-unittest.txt
- R-04: pass - public route.py and run_task.py subprocesses operate on the Studio-produced contract; the missing assessment and hash-mutated stale assessment refuse before runtime-attempt creation with the required messages, and the admitted fake-devin case validates persisted source, requirementsHash, Jev request id, admitted tool/model/effort/tier, zero deviation and resource-probe metadata rather than only process exit evidence: .agentsflower/tasks/.runtime/T-485.evidence/T-485.artifact-review.txt .agentsflower/tasks/.runtime/T-485.evidence/T-485.check-unittest.txt
- R-05: pass - the repair stays test-only and narrow, TypeSafe/Jev and devin are explicit local simulations with no live-provider claim, the POSIX Worktree defect and external-boundary/seed statements are supported by source and reproduction evidence, and both scoped unittest plus git diff hygiene passed in the exact-SHA checkout with no environmental flake needed or observed evidence: .agentsflower/tasks/.runtime/T-485.evidence/T-485.boundary-review.txt .agentsflower/tasks/.runtime/T-485.evidence/T-485.check-unittest.txt .agentsflower/tasks/.runtime/T-485.evidence/T-485.check-git-diff-check.txt .agentsflower/tasks/.runtime/T-485.evidence/T-485.incremental-diff.txt
New defects (outside the task):
- none observed
Cannot verify, needs:
- none
Proposed memory updates:
- none
