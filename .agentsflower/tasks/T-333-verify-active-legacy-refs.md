# T-333: Verify active legacy references (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-279 @ 2bd6ea6a447a3f07182434f0427519fc711f2790
Independent check: none - independent verifier

## Goal

Independently verify T-279's artifact at the exact SHA `2bd6ea6a447a3f07182434f0427519fc711f2790` in a fresh
detached checkout and session. T-279 swept live-instruction files
(roles/, commands/, live docs, .agentsflower/README.md) for stale
`.agentflow` layout references and corrected the one live hit:
protocol.md:318 block-marker names `agentflow:begin`/`agentflow:end`
-> `agentsflower:begin`/`agentsflower:end`.

Procedure, fixed: (1) read the diff and the Result's kept-lines
enumeration; (2) independently re-run the sweep (`rg -n '\.agentflow'`
over the allowed scope) and confirm zero hits remain in live files;
(3) additionally sweep for the no-dot class the pinned regex missed
(`agentflow:` and `agentflow_` tokens) in the same scope and confirm
each remaining hit is a real current identifier (env vars, MCP tool
names, product name); (4) verify the corrected marker names are the
ones install.py actually writes (BEGIN/END constants vs LEGACY_*);
(5) verify every historical file listed as kept is byte-unchanged vs
the parent commit; (6) run the Checks; (7) baseline - show
protocol.md:318 carried the old marker names on the parent commit.

## Acceptance criteria

- [ ] V-01: Zero `.agentflow` hits in live-instruction scope
  (roles/, commands/, the enumerated live docs, .agentsflower/README.md)
  at this SHA - independently re-swept.
- [ ] V-02: The corrected markers `agentsflower:begin`/`agentsflower:end`
  are exactly what install.py writes today (constants verified), and
  the old `agentflow:` names remain handled only via LEGACY_*
  compat constants.
- [ ] V-03: Every file enumerated as kept/historical is
  byte-identical to the parent commit - verify each, not a sample.
- [ ] V-04: No remaining live doc instructs a path/name that does not
  resolve - for each residual `agentflow` token in scope, show the
  real code identifier it names (env var, MCP tool name, constant).
- [ ] V-91: Baseline - the same sweeps on the parent commit show the
  stale markers at protocol.md:318 and the identical kept set.
- [ ] V-92: Full suite green at this SHA (or failures shown identical
  on the unmodified base).
- [ ] V-93: Caller chain - follow one live instruction end-to-end:
  open the protocol section that names the markers, run the install
  path that writes them on a temp fixture, and show the written block
  uses the corrected names.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result

Outcome: completed
Verdict: partial
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (Ran 719 tests in 504.433s, OK, skipped=6; run at SHA 2bd6ea6, exit 0)
- `git diff --check` -> pass (worktree clean; `git diff --check cdd0683..2bd6ea6` also clean)
Criteria:
- V-01: pass - independently re-ran `rg -n '\.agentflow' .agentsflower/roles .agentsflower/commands .agentsflower/docs` at 2bd6ea6: exactly 25 hits, all inside the 5 enumerated historical files - stage9-orchestration-handoff.md:52; stage-revalidation.md:4,15,18; skills-ecosystem-catalog.md:5; skills-implementation-roadmap.md:13,39,74,85,143,170; agentflow-production-roadmap.txt:26,38,39,47,50,52,63,68,76,85,88,92,111,118. Zero in roles/, commands/ and every live doc; `rg -n '\.agentflow' .agentsflower/README.md` -> no hits.
- V-02: pass - install.py:113-116 `BEGIN, END = "<!-- agentsflower:begin -->", "<!-- agentsflower:end -->"` and `GBEGIN, GEND = "# agentsflower:begin", "# agentsflower:end"` are what the installer writes; the old names exist only as `LEGACY_BEGIN/LEGACY_END`/`LEGACY_GBEGIN/LEGACY_GEND` (`<!-- agentflow:begin -->` etc.), passed to merge_block at install.py:529,535 for upgrade handling. Repo entry points carry the new names: AGENTS.md:5,17; CLAUDE.md:3,10; .gitignore:8,13.
- V-03: pass - blob-hash comparison `git rev-parse cdd0683:<f>` vs `2bd6ea6:<f>` for each enumerated file, not sampled: stage9-orchestration-handoff.md, stage-revalidation.md, skills-ecosystem-catalog.md, skills-implementation-roadmap.md, agentflow-production-roadmap.txt, stage10-functional-repair-brief.md, improvement-plan.md, project-plan.md, release-validation.md, tasks/T-231-audit-agentflow-occurrences.md, .agentsflower/README.md - all 11 IDENTICAL.
- V-04: partial - the procedure-pinned token classes fully resolve: `agentflow:` -> 0 hits in scope; `agentflow_` -> only the historical roadmap plus graft-integration-spec.md:125, and all five names are real MCP tools (mcp_server.py:193 agentflow_status, 198 agentflow_get_task, 203 agentflow_run_gate, 209 agentflow_query_ledger, 215 agentflow_accept_task). Reading "residual agentflow token" case-insensitively as the criterion's own env-var example implies, one token does not resolve: `AGENTFLOW_GRAFT` in .agentsflower/docs/graft.md:36 and .agentsflower/docs/graft-integration-spec.md:154,270 names a documented opt-in env var that no file reads - `git grep -n AGENTFLOW_GRAFT 2bd6ea6` hits only those docs plus tasks/T-116 (design record); graft tools are enabled only by `--enable-graft-tools` (mcp_server.py:243), also for the installed `agentsflower` CLI which delegates to the same bundled tools. Live doc graft.md:36 therefore instructs a name that does not resolve; the gap predates T-279 and sits outside its pinned `.agentflow`-layout mandate. All other residual classes verified real: 26 distinct AGENTFLOW_* env vars resolve to readers in .agentsflower/tools (including the dynamic AGENTFLOW_MACHINE_<TOOL>_MAX at machine_capacity.py:237) and AGENTFLOW_REAL_PLATFORM in tests/test_scenarios.py:424; `AgentFlow` product name plus the `agentflow` console-script alias (pyproject.toml:27) are real; release-validation.md:95 names the author's repository URL, not a layout path.
- V-91: pass - `git show cdd0683:.agentsflower/docs/ai-handoff-protocol.md` line 318 carried `agentflow:begin`/`agentflow:end` verbatim; `git grep -n '\.agentflow' cdd0683 -- .agentsflower/roles .agentsflower/commands .agentsflower/docs` -> the same 25 hits (identical kept set), and the identical 25-hit set exists at contract commit 88b02b0 (verified ancestor of 2bd6ea6).
- V-92: pass - full suite green at this SHA (see Checks; two prior runs also exited 0).
- V-93: pass - ran `python .agentsflower/tools/install.py <temp>\t333-install-fixture --git-init` on a disposable fixture: generated AGENTS.md:3,15 and CLAUDE.md:3,10 contain `<!-- agentsflower:begin -->`/`<!-- agentsflower:end -->`, .gitignore:1,6 contain `# agentsflower:begin`/`# agentsflower:end`; `rg 'agentflow:(begin|end)'` over the generated files -> no hits.
New defects (outside the task):
- `AGENTFLOW_GRAFT=1` is documented as an enable path (.agentsflower/docs/graft.md:36; .agentsflower/docs/graft-integration-spec.md:154,270) but is never read by any code - only `agentsflower mcp --enable-graft-tools` works (mcp_server.py:243). Doc-vs-code gap predates T-279.
Cannot verify, needs:
- none
Proposed memory updates:
- Wire `AGENTFLOW_GRAFT` as an env opt-in alongside `--enable-graft-tools`, or remove the dead name from graft.md and the spec - a new developer task; T-116's design promised the opt-in and the docs instruct it today.
