# T-468: CLI/MCP public-surface evidence audit and gaps (F24a interfaces, decomposed from T-283)

Role: developer
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-282, T-266
Independent check: tester
Branch: t-468-e2e-cli-mcp-public-surfaces
Worktree: E:/Projects/AgentFlow/worktrees/t-468-e2e-cli-mcp-public-surfaces
Resume: none

## Goal

Close the public-interface evidence gap without duplicating accepted coverage: inventory existing CLI and MCP proofs, execute the applicable public-entry checks, and add only missing discriminating regression coverage for cross-surface consistency in a new interfaces-focused test file. Defects found become precise seed proposals in the Result, not silent patches.

## Read first

- `.agentsflower/tools/cli.py` (unified public CLI)
- `.agentsflower/tools/mcp_server.py` and `.agentsflower/tests/check_mcp.py` (real stdio handshake proof and optional-SDK boundary)
- `.agentsflower/tests/test_cli.py`, `.agentsflower/tests/test_mcp_server.py`, `.agentsflower/tests/test_project_cli.py` (existing coverage and fixture style)
- `.agentsflower/tests/test_scenarios.py` (disposable fixture style)
- `.agentsflower/docs/stage10-functional-repair-brief.md` (F24a)

## Allowed files

- `.agentsflower/tests/test_e2e_interfaces.py`

## Do not touch

- Product code, other test files, state files, ledger rows, remotes, pushes, deployment.
- `CHANGELOG.md`, `.agentsflower/VERSION`, `.agentsflower/state/decisions.md` - Stage-10 release bookkeeping is centralized in T-376.

## Port

PORT=8935

## Acceptance criteria

- [ ] I-01: The Result maps the required CLI and MCP public behaviors to the exact pre-existing tests/checks that already prove them, and names any remaining gap precisely.
- [ ] I-02: CLI evidence is executed or added for subprocess use in a disposable project, including project discovery, ledger/gate/done or equivalent lifecycle operations, argument passthrough and exit codes.
- [ ] I-03: MCP evidence is executed or added through a real stdio handshake or the existing public `check_mcp.py` proof; if the optional SDK/network boundary is unavailable, that limitation is explicit and not represented as a pass.
- [ ] I-04: Cross-surface consistency evidence proves CLI and MCP observations agree with the same fixture's Task Files and ledger state; internal-only helper calls are never counted as the public operation.
- [ ] I-05: `.agentsflower/tests/test_e2e_interfaces.py` contains only discriminating missing-link coverage (no copy-paste duplication of already accepted tests), executes nonzero cases, and every defect or unproven boundary is reported with a proposed seed.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_e2e_interfaces.py` - I-02, I-03, I-04, I-05
- `python -m unittest discover -s .agentsflower/tests` - I-01, I-05
- `git diff --check` - hygiene

## Result
