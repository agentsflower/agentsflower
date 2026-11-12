# T-283: End-to-end user checks (F24a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-282
Independent check: tester
Branch: t-283-e2e-user-checks
Worktree: E:/Projects/AgentFlow/worktrees/t-283-e2e-user-checks
Resume: none

## Goal

Exercise the real user path end-to-end through normal entry points: Studio -> Task File -> Jev assessment -> worker -> Tester -> review -> gate, plus retry/migration/recovery flows - no internal-only shims. Runs after all leaves land; findings become new seeds, not silent patches.

## Read first

- `.agentsflower/tools/` entry points (studio.py, cli.py, run_task.py, gate.py)
- `.agentsflower/tests/` e2e-adjacent suites
- protocol acceptance section

## Allowed files

- `.agentsflower/tests/`
- `.agentsflower/docs/`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] E-01: The Studio->Task->Jev->worker->Tester->review->gate chain executes via public
  entries on a disposable fixture, evidence in Result.
- [ ] E-02: Retry, migration and recovery flows each execute once via normal entries.
- [ ] E-03: Any defect found is filed as a new seed + ledger row, not patched in place.
- [ ] E-04: Suite remains green; evidence dir records each executed flow.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
