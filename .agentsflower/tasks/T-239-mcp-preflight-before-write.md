# T-239: MCP preflight before any write (F04a)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-303
Independent check: tester
Branch: t-239-mcp-preflight-before-write
Worktree: E:/Projects/AgentFlow/worktrees/t-239-mcp-preflight-before-write
Resume: none

## Goal

`install()` plans the MCP merge too late: `plan_mcp_config` runs near the
end of `install()` (after the real `git init` subprocess, AGENTS.md/.gitignore/
pointer `plan.write`s, `machine_capacity.register_project`, and other side
effects). A malformed JSON config or a foreign `agentsflower`/`agentflow`
entry the installer did not write raises SystemExit only AFTER git init
executed, project files were written, and the project was registered -
the refusal arrives when half the install already happened.

Move the MCP validation to preflight: when `--mcp` is requested, the
config file's parseability and the foreign-entry check must run BEFORE
any write, git init, registration or AGENTS mutation. The actual merge
plan.write can stay in plan order; what must move (or be split) is the
refusing validation so that a refusal leaves the target completely
untouched. Keep the existing refusal semantics and messages; a valid or
absent config behaves exactly as today.

## Read first

- `.agentsflower/tools/install.py` (`install()` control flow, real
  `git init` subprocess near line ~350, `plan_mcp_config` ~281,
  invocation ~508, `register_project` call, AGENTS write block)
- `.agentsflower/tests/test_install.py` for install fixtures

## Allowed files

- `.agentsflower/tools/install.py`
- `.agentsflower/tests/test_install.py`

## Do not touch

- `plan_mcp_config`'s merge semantics, refusal messages, or the
  managed-legacy `agentflow` re-pointing logic.
- Any other tool file, state files, remotes.

## Acceptance criteria

- [ ] M-01: `--mcp` with malformed JSON config -> SystemExit naming the
  problem AND zero side effects: no .git created, no files written, no
  project registration (verify by filesystem + ledger state).
- [ ] M-02: `--mcp` with a foreign `agentsflower`/`agentflow` entry ->
  same zero-side-effect refusal.
- [ ] M-03: Valid/absent config, managed-legacy re-point, and all
  non-mcp flows behave exactly as before (regression guard).
- [ ] M-04: Regression coverage executes nonzero cases for M-01/M-02
  asserting the absence of each named side effect, not just the refusal.
- [ ] M-05: Ordering proof - trace the refusal exit path for BOTH refusals
  through the real install() call sequence and enumerate every earlier
  statement that could produce a filesystem/registration/git side effect;
  prove each is unreachable before the refusal (list the checked sites in
  the Result).

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"`
- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err); ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad) <= {'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing'}); sys.exit(0 if ok else 1)"`  # full suite; tolerates only the two documented pre-existing defects (watchdog flake, git_init dry-run plan)
- `git diff --check`

## Result
Outcome: completed
Change: 9592ac5cbb909562f81458ba0966042f4ff5f7d2 on t-239-mcp-preflight-before-write
Files:
- .agentsflower/tools/install.py - install() runs plan_mcp_config on a throwaway dry Plan right after the workspace repository checks and before the first git call (the same pattern the migrating update uses); the real merge keeps its place at the end of install(). Module docstring updated to state the before-any-write refusal.
- .agentsflower/tests/test_install.py - two regression tests asserting both refusal kinds leave the target untouched.
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"` -> pass (29 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> pass (745 passed / 0 failed, 6 skipped)
- `git diff --check` -> pass (clean)
Criteria:
- M-01: pass - test_mcp_refusal_preflight_leaves_repo_untouched and the malformed subcase of test_mcp_refusal_preflight_leaves_target_untouched in .agentsflower/tests/test_install.py: SystemExit names the config file and "not valid JSON"; asserted equal rglob listings before/after, no .git directory on the git-init target, no .agentsflower/, AGENTS.md content unchanged, same HEAD, and no registry.lock or registry.json under AGENTFLOW_MACHINE_STATE_DIR.
- M-02: pass - the foreign agentsflower and foreign agentflow subcases of test_mcp_refusal_preflight_leaves_target_untouched: SystemExit names the offending key; identical zero-side-effect assertions hold.
- M-03: pass - plan_mcp_config is untouched and still runs at the end of install(); test_mcp_flag_is_opt_in_and_writes_config, test_mcp_merge_preserves_foreign_config_and_is_idempotent, test_update_repoints_managed_legacy_mcp_entry, test_update_mcp_migration_keeps_managed_canonical_and_refuses_conflicts and the whole 745-test suite pass.
- M-04: pass - both new tests drive the real non-dry install() refusals and assert the absence of each named side effect (filesystem listing equality, .git absence, registry file absence, HEAD and git status).
- M-05: pass - ordering proof in the checked-sites list below.
M-05 checked sites (every install() statement before the new preflight at install.py lines 387-392):
1. Plan(dry) construction, target.resolve(), target.is_dir() - memory and read-only.
2. target == TEMPLATE_FLOW.parent - comparison only.
3. .agentsflower/.agentflow protocol .exists() reads feeding the both-layouts and legacy-only SystemExits - those refusing branches exit without side effects.
4. workspace.json exists()/read_text on the update+workspace path - read only.
5. nested_repos() iterdir and the per-repo .git exists() checks in the workspace block - reads; their SystemExits exit cleanly.
6. The new preflight itself: the MCP_CONFIGS membership check, then plan_mcp_config on Plan(dry=True): cfg.exists()/read_text and json.loads reads only; on a dry Plan, plan.write only appends action strings. The malformed-JSON SystemExit (M-01) and the foreign-entry SystemExit (M-02) are raised here.
First side-effecting statements, all after the preflight and unreachable on either refusal path: the git rev-parse subprocess (read-only), both git init subprocesses, the update path's git status --porcelain scan, legacy_flow rename/_merge_protected/rmdir and the leftover rename (migrating), every plan.copy/plan.write site (.agentsflower files, stubs, template-source.json, workspace.json, AGENTS.md/CLAUDE.md, .gitignore, .claude command pointers), migrate_mcp_configs writes, machine_capacity.register_project, the initial-commit plumbing (git add/write-tree/commit-tree/update-ref), and the late plan_mcp_config merge write.
Found, not fixed:
- none
Proposed memory updates:
- none
