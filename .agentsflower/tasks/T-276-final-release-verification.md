# T-276: Final-release verification (F21b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-275
Independent check: tester
Branch: t-276-final-release-verification
Worktree: E:/Projects/AgentFlow/worktrees/t-276-final-release-verification
Resume: none

## Goal

Release verification must distinguish local evidence from remote CI and re-verify the actually-landed artifact: update `release-validation` conventions and tester contract requirements so a merged artifact's final check runs on the landed SHA (per T-275), and release records never claim remote CI that did not run.

## Read first

- `.agentsflower/docs/release-validation.md` (or closest existing doc)
- `.agentsflower/docs/ai-handoff-protocol.md` (acceptance/verification sections)
- `.agentsflower/tools/gate.py`, `accept.py` (T-275 landed-SHA machinery) reference

## Allowed files

- `.agentsflower/docs/`
- `.agentsflower/tests/test_done_gate.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] F-01: Release-validation docs require a fresh Tester+review on the full landed
  artifact, not the pre-merge SHA alone.
- [ ] F-02: Local-suite and remote-CI claims are textually distinguished; a missing remote run is
  recorded as missing, not implied.
- [ ] F-03: Tester contract conventions match what the gate enforces after T-275.
- [ ] F-04: Regression coverage executes nonzero verification-convention cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
