# T-211: Restore CI and distribution checks

Role: developer
Tool: devin
Stage: 9
Depends on: T-210
Independent check: tester
Branch: t-211-restore-ci-and-distribution-checks
Worktree: E:/Projects/AgentFlow/worktrees/t-211-restore-ci-and-distribution-checks
Resume: none

## Goal

Make the GitHub Actions unit, package and MCP jobs execute the AgentsFlower
checks against the current layout. Keep the configured OS and Python matrix.
Run build and install checks in disposable environments only. The Stage 9
release check records the Actions run on the final integrated SHA.

## Read first

- `.github/workflows/ci.yml`
- `.agentsflower/tests/check_package.py`
- `.agentsflower/tests/check_mcp.py`
- `pyproject.toml`
- `setup.py`

## Allowed files

- `.github/workflows/ci.yml`
- `.agentsflower/tests/check_package.py`
- `.agentsflower/tests/check_mcp.py`
- `.agentsflower/docs/release-validation.md`

## Do not touch

- `.agentsflower/tools/`
- `.agentsflower/tasks/`
- `.agentsflower/state/`
- Git remotes, tags, deployment, other repositories, or publishing.

## Acceptance criteria

- [ ] C-01: The unit job discovers `.agentsflower/tests` on the existing Windows, Linux and macOS matrix with Python 3.10, 3.11 and 3.12.
- [ ] C-02: The package job builds and installs wheel and sdist in clean environments. The installed `agentsflower` command works outside the source checkout and installs the `.agentsflower` layout into a disposable project.
- [ ] C-03: The MCP job starts the installed server via stdio in a disposable environment and executes a read-only request against it. Package, template resource and installed-server paths use their actual names.

## Checks

- `python -m unittest discover -s .agentsflower/tests` - tests invoked by the unit job.
- `python .agentsflower/tests/check_package.py` - wheel and sdist integration.
- `python .agentsflower/tests/check_mcp.py` - MCP stdio integration.
- `git diff --check` - patch hygiene.

## Result
