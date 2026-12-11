# T-478: Review CLI/MCP public-surface evidence (review tester)

Role: tester
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-468
Independent check: none - independent reviewer
Verifies: T-468 @ b6373203fed4289847c4cc10b8b6ea0d32845217

## Goal

Review-only verification of T-468's public CLI/MCP evidence artifact at exact SHA
`b6373203fed4289847c4cc10b8b6ea0d32845217` in the disposable checkout. Assess scope,
soundness, evidence adequacy, discrimination and honesty by checklist. Do not modify
the checked artifact or product state.

The artifact commit intentionally does not carry the T-468 Result. Read the current
main Task File `E:/Projects/AgentFlow/code/.agentsflower/tasks/T-468-e2e-cli-mcp-public-surfaces.md`
for the claims under test; use the copy inside the artifact checkout only for the
contract text, never as proof of the Result. Report `fail` only for a concrete
contradiction you can cite, or `partial` with the specific gap.

## Read first

- `.agentsflower/tasks/T-468-e2e-cli-mcp-public-surfaces.md` (contract under test; Result is in the main folder)
- `.agentsflower/tests/test_e2e_interfaces.py` (artifact under review)
- `.agentsflower/tests/test_cli.py`, `.agentsflower/tests/test_mcp_server.py`, `.agentsflower/tests/test_project_cli.py`, `.agentsflower/tests/test_scenarios.py` (pre-existing evidence the Result inventory cites)
- `.agentsflower/tools/cli.py` and `.agentsflower/tools/mcp_server.py` (public surfaces being exercised)

## Allowed files

- `.agentsflower/tasks/.runtime/T-478.evidence/` (evidence output only; name files `T-478.*`)

## Do not touch

- Git refs, worktrees, branches, product/source files, Task Files other than this task's own Result, state files, ledger rows, remotes, pushes, deployment. Review is read-only except for `T-478.evidence` and this task's Result.

## Acceptance criteria

- [ ] R-01: [review] the exact commit changes only `.agentsflower/tests/test_e2e_interfaces.py`; the diff has no product, state, Task File, runtime, remote or deployment side effects, and the file addition matches the single Allowed file.
- [ ] R-02: [review] the Result's public evidence map is accurate and precise: cited pre-existing CLI/MCP/scenario/install tests exist and cover the claimed behaviors, and the remaining gaps said to be closed were genuinely absent before this artifact.
- [ ] R-03: [review] the new CLI coverage is discriminating and meaningful: it uses the public `cli.py` as a subprocess in a disposable project, exercises nonzero lifecycle and negative/exit-code cases, and would fail if project discovery, task launch admission, gate/done/ledger/accept routing, passthrough or exit propagation were bypassed.
- [ ] R-04: [review] the new MCP coverage is discriminating and honest: when the optional SDK exists it uses a real stdio client rather than internal handler calls, compares cross-surface observations with fixture Task File/ledger state and CLI output, and the base-interpreter skip is explicit rather than counted as handshake evidence.
- [ ] R-05: [review] the artifact adds only missing-link coverage rather than copy-paste duplication, the Result's defect/boundary/seed statements are supported, and the verbatim scoped unittest plus `git diff --check` are clean in the exact-SHA checkout modulo precisely identified environmental boundaries.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_e2e_interfaces.py` - R-03, R-04, R-05
- `git diff --check` - R-01, R-05

## Result

<!-- Result lines: keep `evidence:` last on a line, only claimed paths after it;
     every claimed path must sit inside `.agentsflower/tasks/.runtime/T-478.evidence/`
     and be named `T-478.*`. Never put bare `N/N` tokens on an `evidence:` line. -->
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p test_e2e_interfaces.py` -> pass (2 ran / 0 failed / 1 skipped; the skip is the optional-MCP case in the base stdlib interpreter)
- `git diff --check` -> pass (no output, exit 0)
Criteria:
- R-01: pass - exact HEAD b6373203fed4289847c4cc10b8b6ea0d32845217 has one parent and its commit diff adds only the single allowed test file; no product, state, Task File, runtime, remote or deployment file effect appears in the commit, and the checked worktree stayed clean apart from ignored review evidence; evidence: .agentsflower/tasks/.runtime/T-478.evidence/T-478.commit-shape.txt .agentsflower/tasks/.runtime/T-478.evidence/T-478.worktree-state.txt
- R-02: pass - every cited pre-existing CLI, MCP, scenario, install, project-cli and graft test was found at the cited behavior area; the map's unit-versus-public-entry distinctions are accurate, and parent-checkout probes found no earlier unified-CLI lifecycle test or real-stdio MCP cross-surface comparison, only the narrower check_package and check_mcp proofs the Result distinguishes; evidence: .agentsflower/tasks/.runtime/T-478.evidence/T-478.static-review.txt
- R-03: pass - the CLI test invokes the public cli.py as a subprocess from a nested directory inside a disposable project, completes the simulated worker lifecycle, verifies gate/done/ledger/accept effects, preserves space-carrying arguments, and asserts exact 0/1/2 outcomes for success, missing-task, role-refusal and outside-project cases, so the named routing and propagation bypasses are observable; evidence: .agentsflower/tasks/.runtime/T-478.evidence/T-478.static-review.txt .agentsflower/tasks/.runtime/T-478.evidence/T-478.scoped-unittest.txt
- R-04: pass - with mcp 2.3.0 provisioned in a disposable venv the test uses the official stdio client rather than internal handlers and both interface tests pass with no skip; it compares MCP status, ledger, task-content and gate observations with fixture state and CLI-produced evidence, while the base interpreter has no mcp module and the unittest skip is explicit rather than handshake evidence; evidence: .agentsflower/tasks/.runtime/T-478.evidence/T-478.mcp-venv-unittest.txt .agentsflower/tasks/.runtime/T-478.evidence/T-478.scoped-unittest-verbose.txt .agentsflower/tasks/.runtime/T-478.evidence/T-478.environment.txt
- R-05: pass - the artifact reuses ScenarioFixture/write_result and adds the two missing public-interface joins rather than copying accepted tests; the no-defect/no-seed statement and the real-provider plus optional-SDK boundaries are consistent with the reviewed evidence, and both verbatim checks are clean at the exact SHA with the base-SDK absence precisely identified; evidence: .agentsflower/tasks/.runtime/T-478.evidence/T-478.scoped-unittest.txt .agentsflower/tasks/.runtime/T-478.evidence/T-478.git-diff-check.txt .agentsflower/tasks/.runtime/T-478.evidence/T-478.static-review.txt
New defects (outside the task):
- none
Cannot verify, needs:
- none
Proposed memory updates:
- none
