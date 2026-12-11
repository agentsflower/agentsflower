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
