# T-468: CLI/MCP public-surface evidence audit and gaps (F24a interfaces, decomposed from T-283)

Role: developer
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-476, T-266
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
Outcome: completed
Change: b6373203fed4289847c4cc10b8b6ea0d32845217 on t-468-e2e-cli-mcp-public-surfaces
Files:
- .agentsflower/tests/test_e2e_interfaces.py - added public subprocess CLI lifecycle/exit-code coverage and conditional real-MCP stdio cross-surface consistency coverage in disposable fixtures.
Checks:
- `python -m unittest discover -s .agentsflower/tests -p test_e2e_interfaces.py` -> pass (2 ran / 0 failed / 1 skipped; the skip is the optional-MCP case in the base stdlib interpreter)
- `python -m unittest discover -s .agentsflower/tests` -> pass (967 ran / 0 failed / 7 skipped)
- `git diff --check` -> pass
Supplementary evidence:
- `C:\Users\Win10Pro\AppData\Local\Temp\af-mcp-venv-t468\Scripts\python.exe -m unittest discover -s .agentsflower/tests -p test_e2e_interfaces.py` -> pass (2 ran / 0 failed / 0 skipped; disposable venv with mcp 2.3.0)
- `python .agentsflower/tests/check_mcp.py` -> pass (wheel built; missing-SDK diagnostic exit 2; real stdio initialize/list_tools/status/query_ledger/invalid-input proof; orchestrator opt-in surface; packaged agentsflower --project <dir> mcp; final line `check_mcp: all checks passed`)
Criteria:
- I-01: pass - the inventory below maps the scoped CLI/MCP public behaviors to exact pre-existing proofs and states the remaining boundaries precisely; evidence: .agentsflower/tests/test_e2e_interfaces.py
- I-02: pass - the new public cli.py subprocess test drives nested project discovery, run, gate verify, done, ledger review/show/add, accept, argument passthrough with spaces, and exit codes 0/1/2 in a disposable project; evidence: .agentsflower/tests/test_e2e_interfaces.py
- I-03: pass - a real MCP stdio handshake executed in a disposable mcp 2.3.0 venv, and check_mcp.py also passed end to end; the base-interpreter skip is explicit and is not counted as the handshake pass; evidence: .agentsflower/tests/test_e2e_interfaces.py
- I-04: pass - MCP stdio status/query_ledger/get_task/run_gate observations matched public CLI ledger/gate outputs and the same fixture's Task File and ledger row exactly; internal helpers were fixture setup/assertion plumbing only, not counted as public operations; evidence: .agentsflower/tests/test_e2e_interfaces.py
- I-05: pass - the new file adds two discriminating missing-link cases without copying the accepted unit/scenario proofs; nonzero positive and negative cases execute, no product defect was found, and no defect seed is needed; evidence: .agentsflower/tests/test_e2e_interfaces.py

Public evidence map:
- CLI discovery and run validation: `.agentsflower/tests/test_cli.py` `DiscoveryTests.test_find_root_walks_up`, `test_state_dir_also_marks_project`, `test_no_protocol_no_state_is_not_a_project`, `test_passthrough_without_project_fails_closed`; `RunTests.test_role_mismatch_starts_nothing`, `test_run_launches_task_tool`, `test_deployer_is_manual_only`, `test_missing_task_file`, `test_missing_role_field`.
- CLI argv/exit routing: `.agentsflower/tests/test_cli.py` `PassthroughTests.test_gate_passthrough_argv_and_exit_code`, `test_done_routes_to_gate_done`, `test_ledger_and_accept_passthrough`, `test_dashboard_open_after_success`, `test_install_uses_sibling_or_bundled_installer`; `ProjectNewTests` and `FrontMatterTests.test_help_and_version`; `.agentsflower/tests/test_project_cli.py` covers project list/attach/unknown-command validation.
- Lifecycle machinery already accepted: `.agentsflower/tests/test_scenarios.py` `test_scenario_bug_fix_simulated_worker`, `test_scenario_contract_change_reverifies_moved_artifact_and_base`, `test_scenario_quota_limit_recovery_simulated`, and `test_scenario_interrupted_merge_resume_simulated` prove the direct tool-level worker/verify/accept and recovery machinery on disposable fixtures; they do not exercise the unified `cli.py` subprocess entry.
- MCP validation and optional surface: `.agentsflower/tests/test_mcp_server.py` `ValidationTests` covers strict IDs, task reads, gate validation/subprocess shape, ledger bounds/roles, status and accept validation; `MissingSdkTests` covers the install-extra diagnostic; `ServerSurfaceTests` conditionally covers exact default/opt-in tool registration and annotations when the SDK is present.
- MCP installer/config proofs: `.agentsflower/tests/test_install.py` `test_mcp_flag_is_opt_in_and_writes_config`, merge/refusal/preflight tests, update/cursor tests; `.agentsflower/tests/test_scenarios.py` `test_migration_repoints_a_managed_mcp_entry_and_refuses_a_foreign_one` covers migration of the client config. These are config-boundary proofs, not protocol handshakes.
- MCP real protocol proof: `.agentsflower/tests/check_mcp.py` (explicit non-unittest integration proof) covers packaging, the missing-SDK boundary, real stdio initialize/list_tools/status/query_ledger invalid-input behavior, orchestrator opt-in and the packaged CLI `mcp` route. It was executed here and passed.
- MCP graft adjunct: `.agentsflower/tests/test_graft.py` `GraftMcpServerTests.test_mcp_functions_wrap_graft` and `test_mcp_validation` cover internal wrapper validation; `ServerSurfaceTests.test_graft_opt_in_adds_read_only_graft_tools` covers conditional registration.

Gaps closed by this task:
- Before this change no test drove a disposable project through the unified public `cli.py` subprocess for run -> gate verify -> done -> ledger -> accept while also asserting argument boundaries and exact child exit codes; existing CLI tests mocked `subprocess.call` or called `cli.main`, and scenario tests invoked `run_task.py`/`gate.py`/`accept.py` directly.
- Before this change no real-stdio MCP test compared `agentflow_status`, `agentflow_query_ledger`, `agentflow_get_task` and public `agentflow_run_gate(task)` output with the public CLI's ledger/gate observations on the same fixture. The new test closes that join without using internal handler calls as evidence.

Remaining boundaries and seeds:
- No product defect was found in the scoped CLI/MCP surfaces; no defect seed is proposed.
- Real provider/model execution stays outside this contract. The existing explicit boundary is `.agentsflower/tests/test_scenarios.py` `test_scenario_real_platform_launch_opt_in`, skipped unless `AGENTFLOW_REAL_PLATFORM=1`; this task used simulated workers and does not claim live-provider evidence.
- The MCP SDK is intentionally optional. In a stdlib-only interpreter the new MCP test skips and is not a pass; in this execution the network/SDK boundary was available, mcp 2.3.0 was provisioned in a disposable venv, and the real handshake passed. No additional seed is proposed because `check_mcp.py` already owns package-level reprovisioning.
Found, not fixed:
- none
Proposed memory updates:
- none
