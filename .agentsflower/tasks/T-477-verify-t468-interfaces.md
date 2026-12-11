# T-477: Verify CLI/MCP public-surface evidence (functional tester)

Role: tester
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-468
Independent check: none - independent verifier
Verifies: T-468 @ b6373203fed4289847c4cc10b8b6ea0d32845217

## Goal

Independently verify T-468's public CLI/MCP evidence artifact at exact SHA
`b6373203fed4289847c4cc10b8b6ea0d32845217` in the disposable checkout. The artifact
is test-only: prove that it really executes through public CLI/MCP boundaries, that
its optional-SDK behavior is honest, and that the developer's execution claims are
reproducible. Do not trust the developer's attempt log or temporary venv as evidence.

The artifact commit intentionally does not carry the T-468 Result. Read the current
main Task File `E:/Projects/AgentFlow/code/.agentsflower/tasks/T-468-e2e-cli-mcp-public-surfaces.md`
for the claims under test; use the copy inside the artifact checkout only for the
contract text, never as proof of the Result.

Fixed procedure: (1) inspect the exact commit and its diff without changing refs;
(2) run the verbatim scoped unittest command in the artifact checkout and preserve
its output; (3) run the public `check_mcp.py` integration proof in the artifact
checkout and preserve its output; (4) record exact counts, skips and boundary
classification; (5) preserve every claimed evidence file under
`.agentsflower/tasks/.runtime/T-477.evidence/` with `T-477.*` names.

## Read first

- `.agentsflower/tasks/T-468-e2e-cli-mcp-public-surfaces.md` (contract under test; Result is in the main folder)
- `.agentsflower/tests/test_e2e_interfaces.py` (artifact under test)
- `.agentsflower/tests/check_mcp.py` (existing public MCP integration proof)
- `.agentsflower/tools/cli.py` and `.agentsflower/tools/mcp_server.py` (public surfaces being exercised)

## Allowed files

- `.agentsflower/tasks/.runtime/T-477.evidence/` (evidence output only; name files `T-477.*`)

## Do not touch

- Git refs, worktrees, branches, product/source files, Task Files other than this task's own Result, state files, ledger rows, remotes, pushes, deployment. Validation is read-only except for `T-477.evidence` and this task's Result.

## Acceptance criteria

- [ ] V-01: [functional] commit `b6373203fed4289847c4cc10b8b6ea0d32845217` is exactly inspectable, has the expected parent/base relationship, and changes only `.agentsflower/tests/test_e2e_interfaces.py`; no product, state, Task File, runtime, remote or deployment change hides in the artifact.
- [ ] V-02: [functional] the verbatim scoped unittest command passes in the exact-SHA checkout with nonzero tests; the CLI lifecycle test really executes, and the MCP test either really executes or is an explicitly reported optional-SDK skip rather than a counted pass.
- [ ] V-03: [functional] the public `check_mcp.py` integration proof is independently executed in the exact-SHA checkout. If third-party network/SDK provisioning is externally unavailable, capture the concrete failure verbatim and classify only that boundary as unverified; never represent a missing SDK or skipped handshake as a successful handshake.
- [ ] V-04: [functional] the executed evidence supports the claimed public-boundary shape: the CLI test uses a real subprocess lifecycle with project discovery, gate/done/ledger/accept observations, passthrough and nonzero exit-code cases; the MCP test uses a real stdio client when available and compares observations with the same fixture state rather than counting internal helper calls as public operations.
- [ ] V-05: [functional] all supporting command output, environment facts and boundary classification are preserved under `T-477.evidence`, and `git diff --check` passes in the artifact checkout.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_e2e_interfaces.py` - V-02, V-04
- `python .agentsflower/tests/check_mcp.py` - V-03
- `git diff --check` - V-01, V-05

## Result

<!-- Result lines: keep `evidence:` last on a line, only claimed paths after it;
     every claimed path must sit inside `.agentsflower/tasks/.runtime/T-477.evidence/`
     and be named `T-477.*`. Never put bare `N/N` tokens on an `evidence:` line. -->
