# T-375: Review MCP preflight before write (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-239 @ 9592ac5cbb909562f81458ba0966042f4ff5f7d2
Independent check: none - independent reviewer

## Goal

Review-only verification of T-239's artifact at the exact SHA
`9592ac5cbb909562f81458ba0966042f4ff5f7d2` in a fresh detached
checkout and session. Do not modify anything.

Read `git show 9592ac5cbb909562f81458ba0966042f4ff5f7d2` and
judge:

- Ordering: the dry-Plan `plan_mcp_config` call site truly
  precedes every write/git/registry side effect in install();
  no earlier statement can already have written.
- Correctness: refusals (invalid JSON, foreign keys) propagate
  as SystemExit before side effects; the real merge still runs
  at the end; plan_mcp_config unchanged.
- Test quality: the two new tests execute the real install()
  refusals and assert absence of side effects concretely.
- Scope: only install.py + test_install.py.
- Honesty: every Result claim matches the code.

## Acceptance criteria

- [ ] R-01: Preflight precedes all writes; merge stays last.
- [ ] R-02: Both refusal kinds abort before any side effect.
- [ ] R-03: Tests assert real behavior with nonzero checks.
- [ ] R-04: Diff scope is the two allowed files.
- [ ] R-05: No Result claim contradicts the code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (clean, no output; `git show --check 9592ac5cbb909562f81458ba0966042f4ff5f7d2` also clean)
Criteria:
- R-01: pass - the preflight `plan_mcp_config(Plan(dry=True), target, mcp_client)` sits at install.py:388-393, before the first git call at :394 and the first real side effect (`git init` subprocess :402/:407). Every statement before it is read-only (Plan construction, resolve, is_dir, exists/read_text, json.loads, nested_repos iterdir, .git exists) or a clean SystemExit; the dry Plan.write only appends action strings (install.py:177-181). The real merge keeps its place at :560-563 as the last write step before the initial-commit plumbing. (evidence detail: commit-show.txt) evidence: .agentsflower/tasks/.runtime/T-375.evidence/T-375.install-preflight-order.txt
- R-02: pass - invalid-JSON and foreign agentsflower/agentflow SystemExits (install.py:334, :336, :346) are raised inside the dry-Plan call at :393 and propagate out of install() before any write, git init, AGENTS.md/.gitignore mutation, register_project (:517-522) or commit (:565-594). Verified on the real non-dry install() by the two new tests, executed here: 29/29 pass. (evidence detail: test-install-run.txt)
- R-03: pass - test_mcp_refusal_preflight_leaves_target_untouched (3 subcases: malformed JSON, foreign agentsflower, foreign agentflow on a --git-init plain folder) and test_mcp_refusal_preflight_leaves_repo_untouched (existing repo) drive install.install(..., dry=False) and concretely assert absence of side effects: equal rglob listings, no .git, no .agentsflower, config text and AGENTS.md unchanged, same HEAD, `git status --porcelain` == "?? .mcp.json", no registry.lock/registry.json under AGENTFLOW_MACHINE_STATE_DIR (patched to self.tmp.name in setUp). (evidence detail: commit-show.txt test-install-run.txt)
- R-04: pass - `git show --stat 9592ac5`: only .agentsflower/tools/install.py (+9/-1) and .agentsflower/tests/test_install.py (+54), exactly the two Allowed files of T-239. (evidence detail: diff-stat.txt)
- R-05: pass - every Result claim verified against the code: preflight placement, dry-Plan pattern matching the migrating update (check=Plan(dry=True); migrate_mcp_configs at :455-456), merge kept at the end, docstring update (:50-52), both refusal message fragments ("not valid JSON", key name), plan_mcp_config untouched by the diff, registry files named in machine_capacity.py (registry.lock :143, registry.json :164). Rechecked numbers: 29/29 test_install.py and "Ran 745 tests ... OK (skipped=6)" reproduced locally. One imprecision below defect level: the Result cites the preflight at "install.py lines 387-392"; the actual block is lines 388-393 - the ordering proof itself is correct. (evidence detail: full-suite-result.txt test-install-run.txt commit-show.txt)
New defects (outside the task):
- none
Cannot verify, needs:
- none
Proposed memory updates:
- none
