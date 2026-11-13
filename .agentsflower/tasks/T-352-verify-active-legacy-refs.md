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
Outcome: completed
Verdict: pass
Checks:
- `grep -rn '\.agentflow' .agentsflower/roles .agentsflower/commands .agentsflower/docs` -> pass (exit 0; exactly 25 hits, all inside keep-listed historical/planning files; 0 in roles/, commands/ and every other docs file)
- `grep -rln 'AGENTFLOW_GRAFT' . --exclude-dir=.git` -> pass (2 files: docs/graft-integration-spec.md - the two "not implemented" annotations; tasks/T-116-graft-architecture-spike.md:70 - a completed task's historical Result)
- `git diff --check` -> pass (exit 0 in the clean detached checkout; `git diff --check cdd0683..651e6f4` on the artifact range also clean)
Criteria:
- V-01: pass - evidence: E:\Projects\AgentFlow\code\.agentsflower\tasks\.runtime\T-352.evidence\sweep-dot-agentflow.txt - independently re-ran the sweep at detached 651e6f4: exactly 25 hits matching the Result's keep-list hit-for-hit (agentflow-production-roadmap.txt x14; skills-implementation-roadmap.md x6; stage-revalidation.md x3; skills-ecosystem-catalog.md x1; stage9-orchestration-handoff.md x1); zero hits in roles/, commands/ and all live docs; `.agentsflower/README.md` swept separately: 0 hits for `.agentflow`/`AGENTFLOW_GRAFT`
- V-02: pass - protocol.md:318 now reads `agentsflower:begin`/`agentsflower:end`; install.py:113-116 constants BEGIN/END/GBEGIN/GEND write exactly these markers (LEGACY_* exist only for compat migration); live AGENTS.md:5,17, CLAUDE.md:3,10 and .gitignore:8,13 all carry `agentsflower:` markers
- V-03: pass - graft.md:36 names only `agentsflower mcp --enable-graft-tools` (env-var alternative removed); graft-integration-spec.md:154-158 marks the `AGENTFLOW_GRAFT=1` launcher gate "never implemented" and names the shipped opt-in; spec:272-276 marks the env var "not implemented"; mcp_server.py:243 registers `--enable-graft-tools` (gated by `if enable_graft:` at :222); run_task.py contains zero graft references - evidence: E:\Projects\AgentFlow\code\.agentsflower\tasks\.runtime\T-352.evidence\graft-env-check.txt
- V-04: pass - 11 of 25 kept hits sit in literal rule-2 keep-list files (catalog, skills-roadmap, stage-revalidation, stage9-handoff); the 14 agentflow-production-roadmap.txt hits are covered by the contract's Do-not-touch clause ("Historical/planning docs (stage handoffs, roadmap, catalog, brief)") and by exclusion from Allowed files; file contents verified a genuine v2.12.0 planning spec ("PROJECT SPECIFICATION: AGENTFLOW PUBLIC RELEASE & PRODUCTION UPGRADE") - keep defensible; the Result honestly flagged that the file is outside the literal rule-2 list
- V-05: pass - evidence: E:\Projects\AgentFlow\code\.agentsflower\tasks\.runtime\T-352.evidence\baseline-cdd0683.txt - read-only `git show cdd0683:<path>` (no checkout; tester changes no git state) confirms at parent cdd06834bae18b5dc973d8c89cf863bd90a7602a (= `git rev-parse 651e6f4^`): protocol.md:318 `agentflow:begin`/`agentflow:end`; graft.md:36 `or AGENTFLOW_GRAFT=1`; spec `gated on AGENTFLOW_GRAFT=1` / `behind AGENTFLOW_GRAFT`
New defects (outside the task):
- none found
Cannot verify, needs:
- nothing - all five criteria verified at the exact Verifies SHA in a clean detached checkout; the full unittest suite is not among this task's ## Checks and was not re-run; the documented intermittent watchdog failure remains tracked under T-350/T-351
Proposed memory updates:
- none beyond what T-279 already proposed
