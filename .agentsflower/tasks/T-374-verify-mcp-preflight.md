# T-374: Verify MCP preflight before write (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-239 @ 9592ac5cbb909562f81458ba0966042f4ff5f7d2
Independent check: none - independent verifier

## Goal

Independently verify T-239's artifact at the exact SHA
`9592ac5cbb909562f81458ba0966042f4ff5f7d2` in a fresh detached
checkout and session. T-239 made `install()` run
`plan_mcp_config` on a throwaway dry Plan before the first
filesystem/git write so MCP config refusals (invalid JSON,
foreign agentsflower/agentflow keys) leave the target completely
untouched. It added two regression tests and updated the module
docstring.

Procedure, fixed: (1) read the diff and Result; (2) run
test_install.py and the two new tests; (3) independently trigger
each refusal (write an invalid mcp.json, then a foreign-key
mcp.json) against a scratch target and verify zero side effects:
no .agentsflower dir, no .git, no registry files, unchanged
AGENTS.md, same HEAD; (4) confirm the preflight call site sits
before any write in install() and the real merge still runs at
the end; (5) confirm plan_mcp_config itself is unchanged.

## Acceptance criteria

- [ ] V-01: Invalid-JSON refusal leaves the target byte-identical
  (no .git, no .agentsflower, no registry files, same HEAD).
- [ ] V-02: Foreign-key refusal leaves the target byte-identical.
- [ ] V-03: Preflight ordering proven: call site precedes every
  write/git call; real merge still at end of install().
- [ ] V-04: Both new tests execute real non-dry refusals with
  nonzero side-effect assertions; test_install.py green.
- [ ] V-05: plan_mcp_config behavior unchanged.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"` -> pass (29 passed / 0 failed, 65.9s)
- `git diff --check` -> pass (clean, exit 0)
- `python -m unittest discover -s .agentsflower/tests -p "test_install.py" -k test_mcp_refusal_preflight -v` -> pass (2/2 new tests)
Criteria:
- V-01: pass - (evidence detail: `.agentsflower/tasks/.runtime/T-374.evidence/verify_refusals.out.txt` case invalid-json (plain dir + existing repo): SystemExit raised, file listing identical, no .git, no .agentsflower, config untouched, AGENTS.md unchanged, HEAD unchanged, `git status --porcelain` shows only `?? .mcp.json`)
- V-02: pass - (evidence detail: same file, cases foreign-agentsflower and foreign-agentflow on both target types: identical zero-side-effect assertions all OK SystemExit names the offending key)
- V-03: pass - preflight at `.agentsflower/tools/install.py:388-393` precedes every write/git/registration site: first subprocess after it is the read-only `git rev-parse` (line 394); git init (402, 407), renames/`_merge_protected`/`rmdir` (469-489), `migrate_mcp_configs` (456, 491), all plan.copy/plan.write (497+), `register_project` (520), the real `plan_mcp_config` merge (560-563) and the initial-commit plumbing (565-592) all follow; `Plan(dry=True).write` only appends action strings (177-181), so the preflight cannot write; everything before 388 is reads/comparisons or refusing SystemExits
- V-04: pass - both new tests call `install.install(..., dry=False, mcp=True)` (real non-dry refusals) and assert absence of each named side effect (rglob listing equality, no .git, no .agentsflower, cfg text identical, HEAD/AGENTS.md/git-status equality, no registry.lock/registry.json); test_install.py green (29/29)
- V-05: pass - `plan_mcp_config` body byte-identical to HEAD~1 (diffed in `.agentsflower/tasks/.runtime/T-374.evidence/install_prev.py`); no registry.lock/registry.json created anywhere (verified with AGENTFLOW_MACHINE_STATE_DIR pointed at a scratch dir)
New defects (outside the task):
- none
Cannot verify, needs:
- nothing
Proposed memory updates:
- none
