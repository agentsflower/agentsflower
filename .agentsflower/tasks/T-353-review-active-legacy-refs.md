# T-353: Review active legacy references (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-279 @ 651e6f4c540e7923e8cff88a16c913b325c07015
Independent check: none - independent reviewer

## Goal

Independent review of T-279's attempt-4 artifact at the exact SHA
`651e6f4c540e7923e8cff88a16c913b325c07015` in a fresh detached
checkout. This is REVIEW, not functional testing: read the diff
closely and judge scope fidelity, correctness of each edit, and
completeness of the sweep. Report findings; do not modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - only the three named docs changed
  (protocol.md, graft.md, graft-integration-spec.md); no code, test,
  state or other file touched.
- [ ] R-02: Correctness - the marker names at protocol.md:318 now
  match install.py's live markers; the graft.md and spec edits are
  literally accurate (enable path exists as named; `AGENTFLOW_GRAFT`
  is indeed unread by any code at this SHA).
- [ ] R-03: Completeness - independently re-scan live files for
  missed same-class drift: stale marker names elsewhere, other
  unimplemented env-var claims, `.agentflow` layout refs in files the
  contract swept.
- [ ] R-04: Honesty of "not implemented" annotations - they are
  additions inside doc prose, clearly marked, not presenting the
  unimplemented var as usable; the shipped opt-in is named correctly.
- [ ] R-05: No hidden edits - no rewording beyond factual correction,
  no dropped content, no formatting churn.
- [ ] R-06: The Result's own claims are accurate - spot-check its
  kept-line enumeration and its pre-existing-failure reproduction
  claims against the tree.

## Checks

- `git diff --check`
- `git show --stat 651e6f4c540e7923e8cff88a16c913b325c07015`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (clean; also clean on the range cdd0683..651e6f4)
- `git show --stat 651e6f4c540e7923e8cff88a16c913b325c07015` -> pass (3 files, 14 insertions / 10 deletions: ai-handoff-protocol.md, graft-integration-spec.md, graft.md only)
Criteria:
- R-01: pass - shown: `git diff --name-only cdd0683..651e6f4` lists exactly the three named docs; no code, test, state or other file in the commit
- R-02: pass - shown: protocol.md:318 now reads `agentsflower:begin`/`agentsflower:end`, identical to live markers in install.py:113-116 (BEGIN/END/GBEGIN/GEND; LEGACY_* are intentional compat constants). Enable path exists as named: tools/cli.py:273 routes `agentsflower mcp` to tools/mcp_server.py, whose argparse at mcp_server.py:243 defines `--enable-graft-tools`. Repo-wide `grep -rn AGENTFLOW_GRAFT` (excl. .git) at this SHA hits only the two new spec annotations and historical tasks/T-116:70 - no code reads the var
- R-03: pass - shown: independent re-scan `grep -rn '\.agentflow' .agentsflower/roles .agentsflower/commands .agentsflower/docs .agentsflower/README.md` returns 25 hits, all inside the 5 historical/planning files (agentflow-production-roadmap.txt 14, skills-implementation-roadmap.md 6, stage-revalidation.md 3, stage9-orchestration-handoff.md 1, skills-ecosystem-catalog.md 1); zero in live files. Stale `agentflow:begin`/`agentflow:end` names survive only as install.py LEGACY_* compat constants. Every AGENTFLOW_* var named in live docs resolves to a code read (AGENTFLOW_REAL_PLATFORM verified at tests/test_scenarios.py:424); AGENTFLOW_GRAFT was the sole unread var and is the one now annotated
- R-04: pass - shown: spec:155-157 marks the gate "(the `AGENTFLOW_GRAFT=1` gate named here was never implemented - the shipped opt-in is `agentsflower mcp --enable-graft-tools`; no launcher gate exists yet)" and spec:272-273 "(shipped as `agentsflower mcp --enable-graft-tools`; the `AGENTFLOW_GRAFT` env var is not implemented)" - clearly marked parenthetical prose, the var is not presented as usable, the shipped opt-in is named correctly
- R-05: pass - shown: `git diff --word-diff=plain cdd0683..651e6f4` shows only the factual substitutions plus the marked additions and the line reflow they forced; every pre-existing sentence is preserved, no unrelated rewording, no formatting churn elsewhere
- R-06: pass - evidence: kept-line enumeration verified line-for-line against my own sweep (all 25 file:line entries match; `git grep` at contract commit 88b02b0 yields a byte-identical 25-hit set, `diff` empty). Changed-line claims land on the stated lines (protocol.md:318, graft.md:36, spec:154-158, spec:272-276). Marker claims verified (AGENTS.md:5,17, CLAUDE.md:3,10, .gitignore:8,13). "33 vars verified" reproduces as 35 regex tokens minus the 2 dynamic prefixes. AGENTFLOW_MACHINE_ and AGENTFLOW_ORCHESTRATOR_ are the 2 dynamic prefixes excluded. Pre-existing watchdog failure reproduced twice (FAIL "managed descendant survived the watchdog" at the artifact SHA, and identically in a pristine `git archive` extraction of base cdd0683). Evidence: .agentsflower/tasks/.runtime/T-353.evidence/T-353.watchdog-single-at-651e6f4.txt .agentsflower/tasks/.runtime/T-353.evidence/T-353.watchdog-single-at-base-cdd0683-archive.txt
New defects (outside the task):
- none beyond those the developer already reported; the watchdog managed-tree kill defect is pre-existing at base and already routed to T-350/T-351 per the T-279 Result
Cannot verify, needs:
- nothing; review-only task, fully checkable at the pinned SHA in the detached checkout provided
Proposed memory updates:
- none
