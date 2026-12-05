# T-T-400: Review dead-code removal (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-280 @ 689600495e5ac4897cf5d894d028b0bd834a42fb
Independent check: none - independent reviewer

## Goal

Review-only verification of T-280's artifact at the exact
SHA `689600495e5ac4897cf5d894d028b0bd834a42fb` in a fresh
detached checkout and session. Do not modify anything.

Read `git show 689600495e5ac4897cf5d894d028b0bd834a42fb` and
judge:

- Removals: every removed symbol is genuinely dead - grep
  the repo for each removed name plus the dynamic-access
  patterns in scope (getattr, importlib on these modules)
  and confirm no reach path; imports removed only where
  truly orphaned.
- Duplicate-probe fix: passing the probed model list into
  select_best_coding_model preserves identical selection
  semantics (same ordering, same fallback behavior on
  empty/failed probes).
- Survivors: the untouched list is accurate - each named
  symbol really does have the claimed live consumers.
- Tests: the once-only-probe test would have failed pre-fix
  and passes post-fix; no existing test weakened.
- Scope: the five allowed files only.
- Honesty: every Result claim matches the code; the
  consumer-search proofs are real commands with real output.
## Acceptance criteria

- [ ] R-01: No removal reachable via the greppable
  dynamic-access patterns.
- [ ] R-02: Probe-fix preserves identical selection semantics
  including empty/failure paths.
- [ ] R-03: Survivor list accurate; tests genuinely pin the
  fix.
- [ ] R-04: Diff scope is the five allowed files; no Result
  claim contradicts the code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (exit 0 on detached worktree and on `git diff --check HEAD^ HEAD`; clean tree at 6896004)
Criteria:
- R-01: pass - independent greps find zero code references to check_port, chat_path, syncCriteriaFromDOM and invalidateTreeCache (no matches outside task/state docs); limit_detection is absent from failover.py post-change and no failover.limit_detection or from-failover import exists anywhere; socket and urllib.error in the parent were used only inside the removed check_port; the dynamic-access scan (getattr, importlib, dunder-import, sys.modules) on all touched modules and their tests finds only the args.json getattr in the CLIs, and no patch target names any removed symbol. evidence: .agentsflower/tasks/.runtime/T-400.evidence/T-400.consumer-searches.txt
- R-02: pass - select_best_coding_model with a models arg builds the same list get_available_models built: identical dict fields, same runtime and per-runtime order, same online filter; preference scan and the models[0] fallback are unchanged; an empty or offline probe yields an empty list which maps to None identically to the pre-fix second-probe-empty outcome; verified empirically by the new test selecting deepseek-r1:8b and the post-fix suite being green. evidence: .agentsflower/tasks/.runtime/T-400.evidence/T-400.test-runs.txt
- R-03: pass - every claimed survivor has its named live consumer read at the call site (get_available_models from select_best_coding_model; select_best_coding_model no-arg from the chat command, the failover emergency fallback and studio; transfer_session_context from its test; chat_completion from the chat command, studio and the test_studio fake seam; FAILOVER_TIERS and _cloud_candidate_state used in get_failover_status; probe_runtime and probe_all_runtimes keep live callers and mocks); the import io claim is accurate; state.criteria and state.treeCache are maintained by their live listeners so the removed functions were genuinely redundant; the new regression test is proven to pin the fix (fails on parent code with the 2-probe assertion, passes post-fix); no existing test weakened - test changes are purely additive and test_failover.py is untouched. evidence: .agentsflower/tasks/.runtime/T-400.evidence/T-400.scope-and-survivors.txt, .agentsflower/tasks/.runtime/T-400.evidence/T-400.prefix-test-failure.txt
- R-04: pass - the commit stat lists exactly 4 files (studio.js, test_local_adapter.py, failover.py, local_adapter.py), a subset of the 5 allowed files; every Result claim independently reproduced: consumer-search commands return the claimed output, suite rerun matches the claimed 833-test count with 6 skips, probe output construction and failover call sites match the code. evidence: .agentsflower/tasks/.runtime/T-400.evidence/T-400.test-runs.txt
New defects (outside the task):
- none (pre-existing stale-treeCache caveat already recorded in known-issues.md and honestly disclosed in T-280's "Found, not fixed")
Cannot verify, needs:
- none
Proposed memory updates:
- none
