# T-218: Repair MCP migration and provider status

Role: developer
Tool: devin
Stage: 9
Depends on: T-217
Independent check: tester
Branch: t-218-mcp-provider-status
Worktree: E:/Projects/AgentFlow/worktrees/t-218-mcp-provider-status
Resume: none

## Goal

Repair managed MCP configuration during migration and make provider status match actual API results without changing third-party settings.

## Read first

- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/docs/project-rules.md`
- `.agentsflower/tools/install.py`
- `.agentsflower/tools/studio.py`
- `.agentsflower/tools/mcp_server.py`

## Allowed files

- `.agentsflower/tools/install.py`
- `.agentsflower/tools/studio.py`
- `.agentsflower/tools/mcp_server.py`
- `.agentsflower/tests/test_install.py`
- `.agentsflower/tests/test_mcp_server.py`
- `.agentsflower/tests/test_studio.py`
- `README.md`
- `GUIDE.md`
- `GUIDE.ru.md`
- `RELEASE_NOTES.md`
- `.agentsflower/VERSION`
- `.agentsflower/state/decisions.md`
- `AGENTS.md`
- `CLAUDE.md`
- `CHANGELOG.md`

## Do not touch

- `.agentsflower/state/tasks.md`
- `.agentsflower/docs/project-plan.md`
- Other projects, production, Git remotes, tags, publication and rollout.

## Acceptance criteria

- [ ] A-01: A recognized managed legacy MCP entry is moved to the existing canonical server without duplicating it or changing other entries. Malformed and unmanaged conflicting configurations fail before any writes; repeated update is idempotent.
- [ ] A-02: A 401 or failed catalogue refresh is not labelled authenticated. Cached data is visibly stale. Successful catalogue access is separate from inference entitlement.
- [ ] A-03: Studio and documentation identify which providers can serve a chat or a worker and which only list models. The README names the actual MCP tools and accurately describes which can write state.
- [ ] A-04: Update VERSION, root version markers, changelog and dated decision as required by project rules. Keep the whole suite green before the commit.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_install.py`
- `python -m unittest discover -s .agentsflower/tests -p test_mcp_server.py`
- `python -m unittest discover -s .agentsflower/tests -p test_studio.py`
- `git diff --check`

## Result
