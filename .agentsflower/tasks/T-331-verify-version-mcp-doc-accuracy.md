# T-331: Verify version + MCP doc accuracy (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-277 @ 46bf92b569a07467a98a6f8e042f8602108c5cb3
Independent check: none - independent verifier

## Goal

Independently verify T-277's artifact at the exact SHA `46bf92b569a07467a98a6f8e042f8602108c5cb3` in a fresh
detached checkout and session. T-277 corrected user-facing doc drift in
README.md, GUIDE.md and GUIDE.ru.md (version badge, MCP tool surface,
mutability labels, missing flags/subcommands).

Procedure, fixed: (1) read the diff and the claims table in the Result;
(2) re-derive each corrected claim against the real code anchors, not
the table's word; (3) execute the real entry points named in the docs
(CLI --help, install.py --help, mcp_server.py tool registrations,
plan_mcp_config on a temp fixture) and compare output to doc text;
(4) re-run the version/claim sweeps independently (own regex over the
three files) confirming no remaining stale claim; (5) run the Checks;
(6) pre-fix baseline - show the drift (2.18.0 badge etc.) on the parent
commit.

## Acceptance criteria

- [ ] V-01: README badge equals `.agentsflower/VERSION` at this SHA;
  independent version-string sweep over all three files finds no other
  stale version.
- [ ] V-02: Every corrected command example (and every still-present
  one) resolves to a real subcommand/flag/tool name at this SHA -
  re-verify a representative set by executing the entry points, not
  only reading.
- [ ] V-03: The documented MCP merge/mutability claims match
  `plan_mcp_config` behavior demonstrated on a fresh temp fixture
  (which files, which keys merged/preserved, managed-entry refusal).
- [ ] V-04: GUIDE.ru.md carries the same corrected claims as GUIDE.md
  in its translated sections.
- [ ] V-05: No invented behavior - every changed doc statement about
  code paths is verifiable in this tree at this SHA.
- [ ] V-91: Pre-fix baseline - the same checks on the parent commit
  show the original drift (badge 2.18.0, `agentsflower_accept_task`,
  run_gate read-only label, missing `--enable-graft-tools`/`done`).
- [ ] V-92: `git diff --check` clean; docs-only change introduces no
  test-suite regression (run the full suite or show it unchanged vs
  base).
- [ ] V-93: Caller chain - at least three doc claims exercised through
  their real entry points (e.g. `agentsflower --help`, `install.py
  --help`, mcp_server tool registrations printed) with real output
  compared to the doc text.

## Checks

- `python -c "import re,pathlib; v=pathlib.Path('.agentsflower/VERSION').read_text().strip(); assert 'version-'+v in pathlib.Path('README.md').read_text(encoding='utf-8'), 'README badge out of sync with VERSION'"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -c "import re,pathlib; v=pathlib.Path('.agentsflower/VERSION').read_text().strip(); assert 'version-'+v in pathlib.Path('README.md').read_text(encoding='utf-8'), 'README badge out of sync with VERSION'"` -> pass (exit 0)
- `git diff --check` -> pass (clean tree; also `git diff --check HEAD^..HEAD` clean)
Criteria:
- V-01: pass - `.agentsflower/VERSION`=2.18.2, README.md:5 badge `version-2.18.2`. Independent regex sweep `\d+\.\d+(\.\d+)?` over all three files: only 2.18.2 (badge), Python 3.10/3.12 (pyproject `requires-python>=3.10`, ci.yml matrix), PS 5.1, historical 2.1 layout (GUIDE 18/95 + ru mirror), `mcp>=2.3,<3` (pyproject optional dep). No stale product version.
- V-02: pass - every corrected example resolves at this SHA, verified by executing entry points (evidence `.agentsflower/tasks/.runtime/T-331.evidence/`): `cli.py --help` lists all doc'd subcommands incl. `done`, `project`, `dashboard` (cli-help.txt); `install.py --help` shows all doc'd flags `--update --dry-run --inside-repo --workspace --repos --git-init --mcp --mcp-client {claude,cursor}` (install-help.txt); `gate.py --help` shows `{task,preflight,endcheck,verify,done,stage}` matching the corrected synopsis exactly (gate-help.txt); `mcp_server.py --help` shows `--enable-graft-tools` and `--enable-orchestrator-tools` with the doc'd tool names (mcp-help.txt).
- V-03: pass - `plan_mcp_config` executed on temp fixtures (mcp_fixture.py, output mcp-fixture-out.txt): merge preserved unrelated top-level key and foreign server; entry points at target's own `.agentsflower/tools/mcp_server.py` with no `--enable-*` flags; cursor writes `.cursor/mcp.json`; malformed JSON refused with STOP before write; foreign `agentsflower` entry refused before write; managed legacy `agentflow` entry re-pointed and dropped. Matches GUIDE.md:145/ru:145 claim exactly (install.py:320-351, MCP_CONFIGS:110, mcp_entry:223-226).
- V-04: pass - GUIDE.ru.md:113 and :117 byte-identical to GUIDE.md; :136 carries all corrected claims in Russian (read-only trio named, run_gate mutates like gate.py, accept_task behind flag, graft tool names + flag, flags-not-role-proof wording).
- V-05: pass - every changed statement anchored at this SHA: badge=VERSION; `agentflow_accept_task` real name (mcp_server.py:215, mut); read-only `ro` annotations on status/get_task/query_ledger (193-211); `agentflow_run_gate` runs real `gate.py` via subprocess `_run` (86-90,122) with `mut` annotation (203); graft tools registered `ro` under `enable_graft` (222-236); flag argparse at 243-246; gate `done` subcommand in gate.py argparse; "core tools never need the SDK" (mcp_server.py:44-47).
- V-91: pass - parent commit `git show HEAD^:` shows the original drift: README badge `version-2.18.0`, `agentsflower_accept_task` typo, "Read-only tools by default" lumping run_gate, gate synopsis without `done`, mcp synopsis without `--enable-graft-tools`; GUIDE.ru.md parent identical per the diff.
- V-92: pass - `git diff --check` clean on tree and on `HEAD^..HEAD`; docs-only change; `python -m unittest discover -s .agentsflower/tests` ran 719 tests, OK (skipped=6) - evidence unittest.txt.
- V-93: pass - four doc claims exercised through real entry points with output compared to doc text: `agentsflower --help` (via cli.py), `install.py --help`, `gate.py --help`, `mcp_server.py --help` + `@server.tool` registrations at mcp_server.py:193-236 printed/read; all outputs stored under `.agentsflower/tasks/.runtime/T-331.evidence/`.
New defects (outside the task):
- none found (T-277's own findings about unlisted-but-real subcommands `studio`/`graft`/`local`/`failover` and the `create` alias are absences, not wrong claims; left as authored)
Cannot verify, needs:
- nothing
Proposed memory updates:
- none
