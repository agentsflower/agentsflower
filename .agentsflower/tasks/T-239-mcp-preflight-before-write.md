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
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
