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
Outcome: completed
Change: 46bf92b on t-277-version-mcp-doc-accuracy
Files:
- README.md - version badge 2.18.0 -> 2.18.2 (= .agentsflower/VERSION); MCP line: real tool names
  (agentflow_accept_task, not agentsflower_accept_task) and accurate default surface
  (agentflow_run_gate is exposed by default and mutates).
- GUIDE.md - gate synopsis gained the real `done` subcommand; mcp synopsis gained the real
  `--enable-graft-tools` flag; MCP paragraph: run_gate is no longer under a "(read-only)" label,
  graft tools documented.
- GUIDE.ru.md - same three corrections mirrored in Russian; "(read-only)" label and flag
  singular/plural wording fixed identically.
Checks:
- `python -c "import re,pathlib; v=pathlib.Path('.agentsflower/VERSION').read_text().strip(); assert 'version-'+v in pathlib.Path('README.md').read_text(encoding='utf-8'), 'README badge out of sync with VERSION'"` -> pass
- `git diff --check` -> pass
- Also run per AGENTS.md before the commit: `python -m unittest discover -s .agentsflower/tests` -> exit 0 (all green)
Criteria:
- V-01: pass - README.md:5 badge now `version-2.18.2`, equals .agentsflower/VERSION (2.18.2). A regex sweep of all three files for `\d+\.\d+(\.\d+)?` found no other stale version string: `2.1` (historical layout, correct by design, GUIDE 18/95 + ru 18/95), `3.10`/`3.10-3.12` (pyproject requires-python>=3.10, ci.yml:19-20), `mcp>=2.3,<3` (pyproject extra), PS `7`/`5.1`, Codex `0.129.0`-class notes absent here.
- V-02: pass - every command example resolved to a real subcommand/flag/tool name; anchors in the claims table below. Two enumerations were completed rather than left wrong: gate subcommands (`done` exists, gate.py:1053-1060) and mcp flags (`--enable-graft-tools`, mcp_server.py:243).
- V-03: pass - GUIDE 145/ru 145 merge claim matches plan_mcp_config (install.py:320-351) exactly: `.mcp.json`/`.cursor/mcp.json` per MCP_CONFIGS (install.py:110), unrelated top-level keys and other servers preserved, entry points at the target's own `.agentsflower/tools/mcp_server.py` with no privileged flags (install.py:223-226), malformed JSON and unmanaged `agentsflower`/`agentflow` entries refused before any write. Demonstrated by executing plan_mcp_config on a temp fixture (merge output preserved foreign key/server; refusals printed).
- V-04: pass - GUIDE.ru.md lines 113, 117, 136 carry the identical corrected claims as GUIDE.md (gate `done`, `--enable-graft-tools`, run_gate not read-only, graft tool names); no EN-vs-RU divergence remains on the touched topics.
- V-05: pass - every corrected statement cites code, not invention: tool names from mcp_server.py @server.tool registrations (193-236), flags from argparse (243-246), gate subcommands from gate.py:1053-1060, version from .agentsflower/VERSION.
- V-06: pass - full claims inventory below; every row maps to a code anchor (file:line) or a filesystem existence check; "corrected" marks a changed doc line.
- V-07: pass - methods per claim in the table: `exec` = real entry point run here (cli.py --help, install.py --help, mcp_server.py --help, gate.py --help, plan_mcp_config fixture run, unittest suite); `read` = code lines cited; `fs` = Test-Path on the named file/dir.

### Claims inventory (all three files; anchors are worktree paths)

README.md
| Doc claim | Anchor | Status / method |
|---|---|---|
| badge `version-2.18.2`, `python-3.10+` | .agentsflower/VERSION; pyproject.toml `requires-python` | corrected (was 2.18.0) / read |
| `agentsflower studio --open`, port 8888; `studio.py --port`; `dashboard/build.py` | cli.py:292-295; studio.py:4466-4467; build.py exists | ok / exec+fs |
| tools/ inventory names (install, run_task, run-task.ps1, cli, studio, gate, accept, ledger, tick, route, plan_route, route_report, quota_groups, machine_capacity, dispatch, hooks, mcp_server) | .agentsflower/tools/ listing | ok / fs; note: highlight list, not exhaustive (unlisted: failover, graft, local_adapter, limit_detection, paths, power_guard, upstream, conductor*.ps1 - not a wrong claim) |
| `run_task.py` / `agentsflower run` in mermaid | run_task.py exists; cli.py:266-270 | ok / fs+read |
| install examples `<project> [--dry-run] [--update]` | install.py:575-577 | ok / exec |
| `pip install build`, `python -m build`, `agentsflower_sdlc-*.whl`, `agentsflower install`, `agentsflower --version` | pyproject `name`/`[project.scripts]`; cli.py:255-259 | ok / read |
| `agentsflower-sdlc[mcp]` extra | pyproject `[project.optional-dependencies] mcp` | ok / read |
| `install.py --update --mcp` | install.py:583 | ok / exec |
| MCP surface sentence | mcp_server.py:193-220 (`agentflow_status`, `agentflow_get_task`, `agentflow_run_gate`, `agentflow_query_ledger` default; `agentflow_accept_task` gated; run_gate annotated mutating), 244-246 | corrected (was `agentsflower_accept_task` + "Read-only tools by default") / exec |
| "The core tools never need the SDK" | mcp_server.py:44-48, SdkMissing path | ok / read |
| `.agentsflower/tests` unittest command | suite ran, exit 0 | ok / exec |
| `release-validation.md`, `docs/assets/dashboard.png`, `CHANGELOG.md`, `RELEASE_NOTES.md`, `LICENSE`, `.agentsflower/README.md`, `GUIDE.md`, `GUIDE.ru.md` | Test-Path true for all | ok / fs |
| ci.yml matrix ubuntu/macos/windows x 3.10-3.12 + package + MCP jobs | .github/workflows/ci.yml:18-70 | ok / read |
| entry points `AGENTS.md`, `CLAUDE.md`, `.claude/commands/`, `agentsflower:begin/end` gitignore block | dirs exist; install.py:109,113-116 | ok / fs+read |
| conductor/autostart helpers Windows-only; PowerShell 7 verified / 5.1 unverified | conductor.ps1, conductor-panel.ps1 exist; matches GUIDE 155/ru 155 | ok / fs |
| "Python 3.10+ stdlib only" | pyproject `dependencies = []` | ok / read |

GUIDE.md (identical claims in GUIDE.ru.md except lines 113/117/136, which were corrected in both)
| Doc claim | Anchor | Status / method |
|---|---|---|
| worker CLIs `claude`, `codex`, `agy`, `devin` | cli.py:54 TASK_TOOLS | ok / read |
| `run_task.py` launcher, `run-task.ps1` wrapper, PS 7/5.1 note | files exist; run-task.ps1 docstring | ok / fs |
| `git init -b main`, `git commit --allow-empty`, `git switch -c` | git built-ins | ok / read |
| install `--dry-run`, `--inside-repo`, `--update`, `--workspace`, `--git-init`, `--repos a,b`, `--mcp`, `--mcp-client claude\|cursor` | install.py:576-586 | ok / exec |
| managed block `agentsflower:begin`/`agentsflower:end`, `.claude/commands/` pointers, existing files kept | install.py:113-116, COMMANDS:109, .claude/commands/ listing | ok / read+fs |
| `ledger.py show` creates the Task Ledger | ledger.py:78-82 (load() creates file) | ok / read |
| `workspace.json`, `!/<folder>` gitignore negation, `Repo:`/`Allowed files` repo-prefixed paths | install.py workspace path; protocol Terms:18 | ok / read |
| old 2.1 layout refusal | install.py layout check (refusal text), section anchor "C. Migrate the old layout" | ok / read |
| package: `agentsflower-sdlc`, `agentsflower/template/`, `agentsflower --version` equals VERSION | pyproject; cli.py:57-59 | ok / read |
| CLI synopsis: install/run/gate/done/accept/ledger/mcp/hooks/dashboard/project | cli.py:252-311 subparsers; `agentsflower --help` | ok + corrected / exec (gate gained `done` per gate.py:1053-1060; mcp gained `--enable-graft-tools` per mcp_server.py:243) |
| `--project` leading position; run/done/dashboard/studio also trailing; pass-through tools take leading only | cli.py:22-26,270,285,290,295 | ok / read+exec |
| `project list\|attach\|new [--inside-repo]\|update`, inside-repo refusal | cli.py:194-249 | ok / read |
| `python .agentsflower/tools/mcp_server.py` = `agentsflower mcp`; `mcp>=2.3,<3` | cli.py:273; pyproject extra | ok / read |
| MCP default tools + flags paragraph | mcp_server.py:193-246 | corrected: run_gate no longer under "(read-only)"; graft tools `graft_query`/`graft_impact`/`graft_symbols` + flag documented / exec |
| `--mcp` merge claim (which file, keys preserved, managed-entry refusal, writes nothing on refusal) | install.py:320-351,223-226,110 | ok / exec (fixture) |
| `machine_capacity.py`, `registry.json`, `AGENTFLOW_MACHINE_STATE_DIR`, slot/PORT lease | machine_capacity.py:46,66,164 | ok / read+fs |
| `AGENTFLOW_SHARED_DISPATCHER` off/shadow/active; `tick.py run` `dispatchShadow`; `dispatch.py` simulates; `run_task.py --dispatch-grant <token>` | tick.py:16,624,719; dispatch.py:1-7,26; run_task.py:2014 | ok / read |
| quota group `<tool>:<group>`, `quota_group` key, `quota-policy.json` (`AGENTFLOW_QUOTA_POLICY`, `off`), `quota-samples.json` (`AGENTFLOW_QUOTA_SAMPLES`), `percent_below`, `pause\|switch\|report`, `sample_max_age_seconds`, `unknown` state | model-options.json:24; tick.py:212-297 | ok / read |
| `conductor.ps1`/`conductor-panel.ps1` Windows-only | files exist | ok / fs |
| `typesafe.md`, `route.py` routing rules | files exist | ok / fs |
| `/start-role`, `/start-session` | .agentsflower/commands/*.md | ok / fs |
| `run_task.py T-NNN <tool>`; `--status`, `--stop`, `--mark-finished`, `--recheck`, `--manual`, `--watchdog` | run_task.py:2006-2016 | ok / read |
| `agentsflower run T-NNN --role developer` reads `Tool:`; `--role` mismatch refused; deployer -> `--manual`; unattended deployer refused | cli.py:115-142; gate.py:383-384 | ok / read |
| worktree `worktrees/<repo>-t-NNN-slug`, branch `t-NNN-slug`, preflight (deny/ownership/ledger), attempt record | gate.py:224-239,310,383+; run_task.py:1016+ | ok / read |
| `gate.py verify T-NNN`; `accept.py T-NNN` (verify, merge, ledger done, cleanup) | gate.py:1053-1058; accept.py:1-17 | ok / read |
| `route.py T-NNN` -> `.runtime/T-NNN.route.json`, `assessment`, `requirementsHash`, `Routing exception:` note | route.py:37-48,469,722,974 | ok / read |
| `AGENTFLOW_<TOOL>`/`_ARGS`/`_PROBE` (`off` refuses unattended), `_MODEL_PROBE=on` opt-in | run_task.py:22-44,88,168-183 | ok / read |
| `AGENTFLOW_WORKER_TIMEOUT` (missing/invalid/`0` = unbounded), `workerTimeout`/`deadline`, `startedAt +` bound fallback, `--watchdog` guarded stop, `AGENTFLOW_MAX_ATTEMPTS` 8, `AGENTFLOW_TASK_TIMEOUT`, `AGENTFLOW_MAX_IDENTICAL_FAILURES` 3, `AGENTFLOW_MAX_TOOL_SWITCHES` 3, `- delegate: on`, `power_guard.py` | run_task.py:1055-1198,1065-1067,1092-1093,1651-1687; power_guard.py exists | ok / read+fs |
| `gate.py done T-NNN` / `agentsflower done`; still-bound PASS reused; trial merge onto base | gate.py:1053-1058,685-701,873-874; cli.py:282-286 | ok / read |
| `hooks.py enable codex` + `--write`, advisory, inert inside worker | hooks.py:4-9,247-251 | ok / read |
| `tick.py status`, `--status` derives from records | tick.py:740; run_task.py:2008 | ok / read |
| `dashboard/build.py` outputs out/index.html+graph.html+roadmap.html; `--demo`; `.agentflow/`+`.agentsflower/` history replay; `snapshot.py save/restore vN`; `evidence:`/`Recurring:`/`References:` syntax in dashboard/README.md | build.py:2-5,82,92,1460; snapshot.py:4-6,37,63; dashboard/README.md | ok / read+fs |
| `.runtime/T-NNN.json`, `stopReason` set {completed,limit,timeout,stopped,dead,environment,verification,implementation}, `recovery` record, `Resume: <sha>`/`start fresh` | run_task.py:123-124,1421-1437,1495+ | ok / read |
| Preflight `## Preflight` deny rules via gate.py | gate.py:383-391 | ok / read |
| Claude Code permission JSON (run-task.ps1, run_task.py allow lines) | informational config, tool paths exist | ok / fs |
| worker argv: codex `exec --sandbox danger-full-access` / `workspace-write`+net; claude `-p --dangerously-skip-permissions` / `--allowedTools Read,Grep,Glob,Bash,Edit`; `agy -p --output-format stream-json` (+`--dangerously-skip-permissions` dev); devin `-p --permission-mode dangerous --respect-workspace-trust false`; model probe `--permission-mode auto`; Antigravity IDE `--manual` only | run_task.py:72-79,177-183,376-391 | ok / read |
| `ledger.py show`; `python -m unittest discover -s .agentsflower/tests`; `check_package.py`, `check_mcp.py`; `release-validation.md` | ledger.py:275-276; suite exit 0; files exist | ok / exec+fs |

Question or reason:
Found, not fixed:
- The `agentsflower` CLI synopsis block in both guides is a curated subset: real but unlisted subcommands `studio`, `graft`, `local`, `failover` (cli.py:272-295) are absent from it; `agentsflower studio` is documented in README.md instead. Not a wrong claim; left as authored.
- README tools/ row is a highlights list, not a complete inventory (omits failover.py, graft.py, local_adapter.py, limit_detection.py, paths.py, power_guard.py, upstream.py, conductor*.ps1). Every name it lists exists; left as authored.
- `agentsflower project new` also accepts the alias `create` (cli.py:222) and `accept` accepts `[--dry-run]` (cli.py:17); not documented in the guides, no contradicting claim.
- `agentflow` remains a console alias of `agentsflower` (pyproject `[project.scripts]`); undocumented in these files, not a drift.
Proposed memory updates:
- none
