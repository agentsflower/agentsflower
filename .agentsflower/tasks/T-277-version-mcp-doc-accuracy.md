# T-277: Version + MCP doc accuracy (F22a)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-242
Independent check: tester
Branch: t-277-version-mcp-doc-accuracy
Worktree: E:/Projects/AgentFlow/worktrees/t-277-version-mcp-doc-accuracy
Resume: none

## Goal

The user-facing docs drifted from the code. Fix factual accuracy in
`README.md`, `GUIDE.md` and `GUIDE.ru.md` so badges, command examples,
real tool/config names, and the MCP mutability claims match what the
code actually does. Known concrete drift: the README version badge
reads `version-2.18.0` while `.agentsflower/VERSION` is `2.18.2`.

Sweep both guides end-to-end for the same class of drift and fix every
mismatch found, including but not limited to: version numbers and
badges, command/flag names that no longer exist, renamed tools or
tool invocations, MCP server name/tool names (`agentflow_*` vs the
names mcp_server.py actually registers), and the documented MCP config
merge/mutability behavior versus `plan_mcp_config`/`MCP_CONFIGS` in
install.py. GUIDE.ru.md must stay in sync with GUIDE.md for the same
corrected claims (it is the Russian mirror).

Docs only - this task changes prose, not behavior. Where a doc claim
describes behavior the code no longer has, fix the doc; where the doc
describes current code correctly, leave it.

## Read first

- `README.md`, `GUIDE.md`, `GUIDE.ru.md` (full sweep)
- `.agentsflower/VERSION`, `.agentsflower/tools/install.py`
  (`MCP_CONFIGS`, `plan_mcp_config`), `.agentsflower/tools/mcp_server.py`
  (registered tool names), `.agentsflower/tools/cli.py` (real subcommand
  and flag names)

## Allowed files

- `README.md`
- `GUIDE.md`
- `GUIDE.ru.md`

## Do not touch

- Any code, tests, state, or `.agentsflower/` file.
- Historical release notes or changelog entries (they record their time).
- Do not bump VERSION itself.

## Acceptance criteria

- [ ] V-01: README version badge equals `.agentsflower/VERSION`
  (currently 2.18.2); no other stale version string remains in the
  three files.
- [ ] V-02: Every command example in the three docs uses real current
  subcommands, flags and tool names (verified against cli.py /
  install.py / mcp_server.py), including MCP tool names.
- [ ] V-03: The documented MCP config merge/mutability claims match
  `plan_mcp_config`'s actual behavior (which files, which keys merged,
  what is preserved).
- [ ] V-04: GUIDE.ru.md carries the same corrections in its translated
  sections; no English-vs-Russian claim divergence on the touched
  topics.
- [ ] V-05: No claim was "fixed" by inventing behavior - every doc
  statement about code paths is verifiable in the current tree.
- [ ] V-06: Systematic sweep - produce a claims table in the Result:
  every command line, flag, tool name, config key, file path and version
  string in the three docs, each mapped to its code anchor (file:line) or
  marked corrected; the table must enumerate all three files' code-claim
  inventory, not a sample.
- [ ] V-07: Verified not assumed - for each corrected behavioral claim
  (MCP merge keys/files, command syntax), demonstrate the verification:
  either execute the real entry point on a fixture (e.g. run
  `plan_mcp_config`/the CLI --help or a dry run capturing real output) or
  cite the exact code lines that prove it; list which method was used per
  claim in the Result table.

## Checks

- `python -c "import re,pathlib; v=pathlib.Path('.agentsflower/VERSION').read_text().strip(); assert 'version-'+v in pathlib.Path('README.md').read_text(encoding='utf-8'), 'README badge out of sync with VERSION'"`
- `git diff --check`

## Result
