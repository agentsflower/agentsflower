# T-352: Verify active legacy references (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-279 @ 651e6f4c540e7923e8cff88a16c913b325c07015
Independent check: none - independent verifier

## Goal

Independently verify T-279's attempt-4 artifact at the exact SHA
`651e6f4c540e7923e8cff88a16c913b325c07015` in a fresh detached checkout
and session. T-279 swept live instruction files for stale
`.agentflow`-era references, corrected block-marker names at
protocol.md:318, and made the `AGENTFLOW_GRAFT` enable-path claims
truthful (graft.md, graft-integration-spec.md).

Procedure, fixed: (1) read the diff and the Result's claims; (2)
independently re-run the sweep - your own `grep -rn` over
`.agentsflower/roles`, `.agentsflower/commands`, `.agentsflower/docs`
and `.agentsflower/README.md` for `\.agentflow` - and compare the
hit set to the Result's 25-hit keep-list (note: rg is not installed
on this host; grep is the documented equivalent); (3) verify every
kept hit is inside a file the contract listed as
historical/planning/keep; (4) verify the changed lines: protocol.md
marker names now match the live markers install.py writes
(`agentsflower:begin`/`agentsflower:end` - check install.py constants
and AGENTS.md/CLAUDE.md); (5) verify the AGENTFLOW_GRAFT claims:
`grep -rln AGENTFLOW_GRAFT` should hit only the two "not implemented"
annotations and T-116's historical Result; confirm the shipped enable
path is `agentsflower mcp --enable-graft-tools` by reading
mcp_server.py's registration and run_task.py's (lack of) graft gate;
(6) pre-fix baseline: check out parent `cdd0683` and show the stale
marker names / false env-var claim existed there.

Suite honesty note: the full unittest suite has a PRE-EXISTING
intermittent failure on this host
(`test_worker_watchdog...test_watchdog_enforces_the_persisted_deadline`
- a spawned descendant survives the watchdog; reproduced at base
`cdd0683`, unrelated to this docs diff; fix tracked under T-350/T-351).
If your Checks run hits it, report it honestly as pre-existing and do
NOT call it a pass; your verdict weighs the criteria, not the suite.

## Acceptance criteria

- [ ] V-01: The sweep finds zero literal `.agentflow` refs in live
  files (roles/, commands/, every live docs file, README.md) at this
  SHA; the 25 kept hits are all inside keep-listed
  historical/planning files.
- [ ] V-02: protocol.md:318 uses `agentsflower:begin`/`agentsflower:end`
  and those match what install.py writes into AGENTS.md/CLAUDE.md.
- [ ] V-03: graft.md names `agentsflower mcp --enable-graft-tools` as
  the only enable path; the two spec sections mark `AGENTFLOW_GRAFT`
  not implemented; no code reads that env var.
- [ ] V-04: Kept-line classification is correct - every kept hit is
  genuinely historical/planning per the contract's keep-list rules;
  `agentflow-production-roadmap.txt`'s keep is defensible.
- [ ] V-05: Baseline confirms the stale refs existed pre-fix
  (parent cdd0683).

## Checks

- `grep -rn '\.agentflow' .agentsflower/roles .agentsflower/commands .agentsflower/docs`
- `grep -rln 'AGENTFLOW_GRAFT' . --exclude-dir=.git`
- `git diff --check`

## Result
