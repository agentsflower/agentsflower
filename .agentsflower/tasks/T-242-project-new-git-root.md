# T-242: Git root for project new (F05b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-242-project-new-git-root
Worktree: E:/Projects/AgentFlow/worktrees/t-242-project-new-git-root
Resume: none

## Goal

`agentsflower project new <path>` unconditionally invokes the installer with
`--inside-repo`. When the new folder already sits inside an existing git
work tree (a parent repository, a home dir under git, a monorepo), the
installer silently binds the fresh project to the PARENT repository's git -
the project's memory and tools run against a repository it does not own and
the user never chose.

Mechanism, pinned (fix in cli.py only): before invoking the installer,
`cmd_project` runs `git -C <target> rev-parse --show-toplevel` (the same
git helper shape install.py uses). If the resolved top-level differs from
the target - i.e. the target is inside a foreign work tree - the command
prints a refusal naming the parent root and stating the explicit opt-in
(`agentsflower project new <path> --inside-repo` keeps today's nested
monorepo behavior, passed through to the installer). Only when the user
explicitly opted in does the nested path run. Outside any work tree, or
inside the target's own repository, the standalone install path is
unchanged. `attach`, `update`, `list` are untouched.

## Read first

- `.agentsflower/tools/cli.py` (`cmd_project`, the `new`/`create` branch)
- `.agentsflower/tools/install.py` (`rev-parse --show-toplevel` guard,
  `--inside-repo`, `--git-init`) - reference only, no changes needed
- `.agentsflower/tests/test_cli.py` for fixture style

## Allowed files

- `.agentsflower/tools/cli.py`
- `.agentsflower/tests/test_cli.py`
- `GUIDE.md`, `GUIDE.ru.md` (the `project new` usage text, incl. the new
  explicit `--inside-repo` opt-in)

## Do not touch

- `install.py` (no installer changes needed - `--inside-repo` exists)
- Other tools, state files, remotes, pushes, deployment.
- `attach`, `update`, `list` subcommands.

## Acceptance criteria

- [ ] G-01: `project new <path>` inside a foreign git work tree refuses:
  exit non-zero, message names the resolved parent root and the explicit
  `--inside-repo` opt-in; the installer is NOT invoked.
- [ ] G-02: `project new <path> --inside-repo` inside a foreign work tree
  runs the nested install deliberately (existing installer behavior).
- [ ] G-03: `project new` outside any work tree and inside the target's
  own repository behave exactly as before (standalone install).
- [ ] G-04: Regression coverage executes nonzero cases: foreign-tree
  refusal, explicit opt-in pass-through, standalone path, unchanged
  attach/update.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_cli.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: d82cfe0 on t-242-project-new-git-root
Files:
- .agentsflower/tools/cli.py - new git_toplevel() probe (same `git -C <target> rev-parse
  --show-toplevel` helper shape install.py uses); `new`/`create` parses an explicit
  `--inside-repo` opt-in and, without it, refuses when the resolved top-level differs
  from the target - the message names the parent root and the opt-in command; the
  installer argv (`--inside-repo` pass-through) and the standalone path are unchanged
- .agentsflower/tests/test_cli.py - ProjectNewTests covering foreign-tree refusal,
  opt-in pass-through, outside-worktree install, own-repo-root install, unchanged
  attach/update
- GUIDE.md, GUIDE.ru.md - `project new <dir> [--inside-repo]` added to the CLI list
  plus a paragraph describing the foreign-worktree refusal and the explicit opt-in
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_cli.py"` -> pass (20 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> fail (704 passed / 1 failed, 6 skipped);
  the single failure is pre-existing and environmental, unrelated to this change - see
  Found, not fixed
- `git diff --check` -> pass (clean)
Criteria:
- G-01: pass - inside a foreign work tree `project new <path>` exits 1 naming the
  resolved parent root and the `project new <path> --inside-repo` opt-in, and the
  installer is not invoked: test_new_inside_foreign_work_tree_refuses in
  .agentsflower/tests/test_cli.py; verified end-to-end on real git (init'd temp repo,
  `project new <sub>` -> exit 1, message names `C:/.../t242_real`)
- G-02: pass - `project new <path> --inside-repo` inside a foreign work tree skips the
  probe and invokes the installer as before: test_new_inside_repo_opt_in_passes_through;
  real-repo smoke run installed 126 actions
- G-03: pass - outside any work tree and at the target's own repository root the
  standalone path invokes the installer identically to before:
  test_new_outside_any_work_tree_installs, test_new_at_own_repo_root_installs
- G-04: pass - ProjectNewTests in .agentsflower/tests/test_cli.py executes the four
  nonzero cases including test_attach_and_update_unchanged (attach registers,
  update argv keeps `--update --inside-repo`, no foreign-tree probe)
Found, not fixed:
- test_install.InstallTests.test_git_init_dry_run_creates_nothing fails on this machine
  for environmental reasons identical at base: %TEMP% sits inside the `C:/Users/Win10Pro`
  git work tree, so install.py's `git rev-parse --verify HEAD` resolves the parent
  repository's HEAD and the dry-run plan omits the initial-commit action. install.py
  and test_install.py are untouched by this change (outside Allowed files); the test
  needs work-tree isolation in its fixture.
- Packaged `agentsflower` entry point (src/agentsflower/cli.py) loads tools/cli.py via
  spec_from_file_location without putting tools/ on sys.path, so `import studio` inside
  cmd_project fails for `project *` subcommands launched from the installed package
  (pre-existing since T-122; works from source checkouts).
- Release metadata (VERSION/CHANGELOG/decisions.md/AGENTS.md version line) intentionally
  not bumped: not in Allowed files; the contract leaves shared release metadata to the
  Orchestrator.
Proposed memory updates:
- known-issues.md: test_git_init_dry_run_creates_nothing fails on machines where the
  user's home folder is itself a git work tree (%TEMP% resolves a parent HEAD); fix is
  fixture isolation, recheck when a scoped test-isolation task runs.
