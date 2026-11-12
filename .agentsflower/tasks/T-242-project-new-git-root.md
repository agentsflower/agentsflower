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
