# T-222: Independently verify legacy installer guards

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 9
Depends on: none
Verifies: T-212 @ f8ba5d6df87a28095c5e57aefd0a21b2ab834153
Independent check: none - tester task

## Goal

Verify T-212 on the exact detached artifact, in an independent session. Use
disposable fixtures, including fresh and canonical cases that must still work.

## Read first

- `.agentsflower/tasks/T-212-guard-legacy-install-entry.md`
- `.agentsflower/tools/install.py`
- `.agentsflower/tests/test_install.py`

## Allowed files

- `.agentsflower/tools/install.py`
- `.agentsflower/tests/test_install.py`
- `.agentsflower/VERSION`
- `.agentsflower/state/decisions.md`
- `AGENTS.md`
- `CHANGELOG.md`

## Do not touch

- Product code, Developer branch and worktree, other projects, remotes, deployment.
- Do not commit or change this contract above the Result heading.

## Acceptance criteria

- [ ] V-01: Independently verify T-212 G-01 on a legacy-only fixture, comparing directory contents before and after the refusal and checking the diagnostic.
- [ ] V-02: Independently verify G-02 for a dual-layout fixture, with and without --git-init. Prove no Git initialization, registry registration or file write occurred.
- [ ] V-03: Independently verify G-03 with fresh and canonical fixtures. Confirm the tested full SHA, the focused results, and the matching release records.

## Checks

- `git rev-parse HEAD` - compare with the full Verifies SHA.
- `python -m unittest discover -s .agentsflower/tests -p test_install.py` - run installer tests in the detached checkout.
- `git status --short` - verify that the review did not modify the checkout.

## Result
Outcome: completed
Verdict: pass
Checks:
- `git rev-parse HEAD` -> pass (f8ba5d6df87a28095c5e57aefd0a21b2ab834153, equals the Verifies SHA; detached checkout)
- `python -m unittest discover -s .agentsflower/tests -p test_install.py` -> pass (21 passed / 0 failed)
- `git status --short` -> pass (no output; the review did not modify the checkout)
Criteria:
- V-01: pass - on my own legacy-only git fixture (`.agentflow/` with protocol marker, VERSION, roles; own files committed) plain `install.py` exited rc=1 with "already holds an AgentFlow installation; run again with --update"; the recursive SHA-256 snapshot of every non-.git entry was identical before/after, no `.agentsflower/` appeared, the redirected machine state dir stayed empty and `git status` stayed clean - evidence: .agentsflower/tasks/.runtime/T-222.evidence/T-222.verify-output.txt .agentsflower/tasks/.runtime/T-222.evidence/T-222.verify_fixtures.py
- V-02: pass - three independent dual-layout fixtures all refused with rc=1 naming both `.agentsflower` and `.agentflow`: a git repo under `--update` (tree identical, HEAD unchanged), a non-repository under `--update`, and a non-repository under `--update --git-init`; in every case the tree snapshot was identical, no `.git` was created where none existed and no `registry.lock`/`registry.json` appeared in the redirected `AGENTFLOW_MACHINE_STATE_DIR`, proving the refusal precedes Git initialization, registration and any write; code order confirms the guards at install.py:250-258 sit before the workspace/git-init block, `machine_capacity.register_project` and all `plan.copy`/`plan.write` calls - evidence: .agentsflower/tasks/.runtime/T-222.evidence/T-222.verify-output.txt .agentsflower/tasks/.runtime/T-222.evidence/T-222.verify_fixtures.py
- V-03: pass - fresh install on an empty git repo succeeded (rc=0, installed VERSION 2.18.1, own AGENTS.md preserved) and `--update` on the committed canonical install succeeded idempotently (rc=0, "Done: 0 action(s)"); a committed canonical-marker-only repo updated cleanly to 2.18.1 with no `.agentflow/` created; tested SHA f8ba5d6df87a28095c5e57aefd0a21b2ab834153 matches Verifies, the focused run is 21/21 OK including both new refusal tests, and release records agree (VERSION 2.18.1, AGENTS.md "AgentsFlower version: 2.18.1", CHANGELOG 2.18.1 entry dated 2026-11-11 with migration note, decisions.md dated entry "T-212 (2.18.1) installer refuses ambiguous layouts before any write") - evidence: .agentsflower/tasks/.runtime/T-222.evidence/T-222.verify-output.txt .agentsflower/tasks/.runtime/T-222.evidence/T-222.checks.txt
New defects (outside the task):
- none
Cannot verify, needs:
- none
Proposed memory updates:
- none
