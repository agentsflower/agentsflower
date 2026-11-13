# T-332: Review version + MCP doc accuracy (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-277 @ 46bf92b569a07467a98a6f8e042f8602108c5cb3
Independent check: none - independent reviewer

## Goal

Independent review of T-277's artifact at the exact SHA `46bf92b569a07467a98a6f8e042f8602108c5cb3` in a
fresh detached checkout. This is REVIEW, not functional testing: read the
diff closely and judge scope fidelity, correctness of each doc edit
against the code, and completeness of the sweep. Report findings; do not
modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - only README.md, GUIDE.md, GUIDE.ru.md
  changed; no code, test, state or `.agentsflower/` file touched;
  VERSION not bumped.
- [ ] R-02: Correctness - every changed claim matches the code at this
  SHA (spot-check each edit against mcp_server.py registrations,
  install.py argparse/plan_mcp_config, cli.py subparsers, VERSION).
- [ ] R-03: Completeness - the sweep did not miss same-class drift:
  independently re-scan the three files for stale version strings,
  nonexistent `agentsflower_*`/`agentflow_*` names, dead flags or dead
  subcommands and confirm the diff caught them all.
- [ ] R-04: EN/RU parity - every corrected GUIDE.md claim has the same
  correction in GUIDE.ru.md; no new divergence introduced.
- [ ] R-05: No hidden edits - no rewording beyond factual correction,
  no dropped content, no formatting churn unrelated to the fix.

## Checks

- `git diff --check`
- `git show --stat 46bf92b569a07467a98a6f8e042f8602108c5cb3`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (no output, exit 0; clean detached checkout at 46bf92b)
- `git show --stat 46bf92b569a07467a98a6f8e042f8602108c5cb3` -> pass (README.md 4, GUIDE.md 6, GUIDE.ru.md 6 changed lines; 8 insertions / 8 deletions; nothing else)
Criteria:
- R-01: pass - `git show --stat` lists only README.md, GUIDE.md, GUIDE.ru.md; `.agentsflower/VERSION` untouched by the commit and reads 2.18.2; no code/test/state/`.agentsflower/` file in the diff.
- R-02: pass - every edit verified against the code at this SHA: badge `version-2.18.2` equals `.agentsflower/VERSION` (the T-277 badge check command exits 0); `gate done` exists (gate.py:1052 registers task|preflight|endcheck|verify|done; stage at :1060); `--enable-graft-tools` is a real argparse flag (mcp_server.py:243, confirmed by running `mcp_server.py --help`) registering read-only `graft_query`/`graft_impact`/`graft_symbols` (mcp_server.py:222-236); default surface is read-only `agentflow_status`/`agentflow_get_task`/`agentflow_query_ledger` plus mutating `agentflow_run_gate` (mcp_server.py:193-212, annotations ro/mut at :190-191); `agentflow_accept_task` only behind `--enable-orchestrator-tools` (mcp_server.py:214-220); `--mcp-client claude|cursor` equals MCP_CONFIGS keys (install.py:110,585); "points at the project's own installed server with privileged tools off" matches mcp_entry invoking mcp_server.py with no flags (install.py:223-226).
- R-03: pass - independent re-scan of all three files: the only `\d+.\d+.\d+` literal is the corrected `2.18.2` badge (`mcp>=2.3,<3` matches pyproject extra, `3.10` matches requires-python); every `agentflow_*`/`graft_*` name in the docs matches a registered tool, no `agentsflower_*` tool name remains; every `--flag` in the three files exists in the tools (`--demo` dashboard/build.py:1456, `--allowedTools` run_task.py:386, `--dispatch-grant` run_task.py, all install/cli/mcp flags confirmed); every documented subcommand exists (cli.py subparsers + pass-throughs, gate.py:1052-1060, ledger.py:268-276). The curated synopsis omitting studio/graft/local/failover is an omission, not a wrong claim (developer noted it; agreed).
- R-04: pass - GUIDE.ru.md:113/117/136 carry the identical corrections as GUIDE.md (gate `done`, `--enable-graft-tools`, ro-vs-mutating tool split, graft tool names); the Russian paragraph mirrors the English claim for claim.
- R-05: pass - 8 changed lines total across 4 hunks, all factual corrections; the only rewording ("The flag" -> "These flags"; expanded default-tools enumeration in README:105) is required to state the corrected facts; no dropped content, no formatting churn; `git diff --check` clean.
New defects (outside the task):
- `.agentsflower/tools/cli.py` docstring line 19 still reads `mcp [--enable-orchestrator-tools]` without `--enable-graft-tools` - same-class doc drift inside a code file, correctly outside T-277's docs-only scope, but a candidate for the next doc sweep.
Cannot verify, needs:
- none
Proposed memory updates:
- none
