# T-334: Review active legacy references (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-279 @ 2bd6ea6a447a3f07182434f0427519fc711f2790
Independent check: none - independent reviewer

## Goal

Independent review of T-279's artifact at the exact SHA `2bd6ea6a447a3f07182434f0427519fc711f2790` in a
fresh detached checkout. This is REVIEW, not functional testing: read the
diff closely and judge scope fidelity, sweep completeness and the
correctness of kept-vs-changed classification. Report findings; do not
modify anything.

## Acceptance criteria

- [ ] R-01: Scope fidelity - only Allowed files changed (roles/,
  commands/, live docs, .agentsflower/README.md); no code, state,
  GUIDE/README root files, or historical docs touched.
- [ ] R-02: Correctness - the protocol.md:318 marker correction names
  the real markers install.py writes (agentsflower:begin/end, not a
  third spelling); the Result's claim that LEGACY_* compat covers the
  old names is true in install.py.
- [ ] R-03: Sweep completeness - independently re-scan the allowed
  scope (both `\.agentflow` and `agentflow:`/`agentflow_` classes);
  confirm no unreported live reference was missed and the kept list
  is complete.
- [ ] R-04: Historical preservation - every file the Result lists as
  kept is unchanged vs parent; the flagged
  agentflow-production-roadmap.txt classification question is
  disclosed honestly.
- [ ] R-05: No hidden edits - the diff is exactly the disclosed
  one-line correction; no rewording, no formatting churn.

## Checks

- `git diff --check`
- `git show --stat 2bd6ea6a447a3f07182434f0427519fc711f2790`

## Result

Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (clean; also clean on the commit range 2bd6ea6^..2bd6ea6)
- `git show --stat 2bd6ea6a447a3f07182434f0427519fc711f2790` -> pass (exactly 1 file: .agentsflower/docs/ai-handoff-protocol.md, +1/-1) evidence: .agentsflower/tasks/.runtime/T-334.evidence/T-334.show-diff.txt
Criteria:
- R-01: pass - `git diff 2bd6ea6^..2bd6ea6 --name-only` lists only .agentsflower/docs/ai-handoff-protocol.md, an Allowed file; no tools/, tests/, state/, task files, root GUIDE/README, or historical docs touched
- R-02: pass - protocol.md:318 now reads `agentsflower:begin`/`agentsflower:end`, exactly the markers install.py writes (BEGIN/END/GBEGIN/GEND constants at install.py:113-116); LEGACY_BEGIN/LEGACY_END/LEGACY_GBEGIN/LEGACY_GEND carry the old `agentflow:` spellings and are actually passed to merge_block at install.py:529 and :535, so the Result's claim that LEGACY_* compat covers the old names is true. AGENTS.md:5,17 / CLAUDE.md:3,10 / .gitignore:8,13 all use `agentsflower:` markers as cited
- R-03: pass - independent re-scan: `rg -n '\.agentflow' .agentsflower/roles .agentsflower/commands .agentsflower/docs` returns exactly the 25 enumerated hits (stage9-orchestration-handoff.md:1, stage-revalidation.md:3, skills-ecosystem-catalog.md:1, skills-implementation-roadmap.md:6, agentflow-production-roadmap.txt:14; 0 in roles/, commands/ and all live docs); identical 25-hit set at contract commit 88b02b0; `.agentsflower/README.md` 0 hits; `agentflow:` class 0 hits in scope; every `agentflow_`-class hit is an AGENTFLOW_* env var or `agentflow_*` MCP identifier, never a `.agentflow` layout ref; no `agentflow-` or bare `agentflow/` leftovers in live files. Kept list complete; zero-hit keep-listed docs confirmed (stage10 brief, improvement-plan, project-plan, release-validation) evidence: .agentsflower/tasks/.runtime/T-334.evidence/T-334.sweep-dot-agentflow.txt, .agentsflower/tasks/.runtime/T-334.evidence/T-334.sweep-at-88b02b0.txt, .agentsflower/tasks/.runtime/T-334.evidence/T-334.sweep-agentflow-underscore.txt, .agentsflower/tasks/.runtime/T-334.evidence/T-334.sweep-agentflow-colon.txt
- R-04: pass - the commit touches only protocol.md, so every file listed as kept is byte-identical vs parent; all 25 kept hits verified at their enumerated lines; the agentflow-production-roadmap.txt classification question is disclosed honestly in the checked Result ("not in the literal rule-2 file list ... flagged for orchestrator confirmation")
- R-05: pass - the diff is exactly the disclosed one-line marker correction (+1/-1, single line); no rewording, no formatting churn; `git diff --check` clean
New defects (outside the task):
- `AGENTFLOW_GRAFT` is documented in graft.md:36 and graft-integration-spec.md:154,270 as an opt-in env var, but no such identifier exists anywhere in .agentsflower/tools/ or .agentsflower/tests/ (pre-existing spec/implementation gap, unrelated to this change); `AGENTFLOW_REAL_PLATFORM` lives in .agentsflower/tests/test_scenarios.py, not tools/. The checked Result's "all exist as real identifiers in .agentsflower/tools/ (33 vars verified)" bullet is true for the roles lines it enumerates but does not cover these doc-file vars; classification as non-layout refs remains correct.
- The checked Result's env-var enumeration lists only roles/ lines; AGENTFLOW_* occurrences in other Allowed files (protocol.md, project-rules.md, typesafe.md, release-validation.md, graft.md, README.md) are covered only by the class-level statement. No live reference was missed.
Cannot verify, needs:
- none for this review's scope (the checked task's `python -m unittest discover -s .agentsflower/tests` claim was not re-run; review-only task, not in this contract's Checks)
Proposed memory updates:
- none
