# T-202: Isolate capacity probe tests from ambient project state

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Backup Tool: devin
Backup Model: swe-2-max, effort=max
Routing exception: Human authorized an auditable worker launch on Devin swe-2-high/max on 2026-11-03; this authorizes worker admission only.
Stage: 8
Depends on: none
Independent check: tester
Branch: t-202-isolate-capacity-tests
Worktree: E:/Projects/AgentFlow/worktrees/t-202-isolate-capacity-tests
Resume: none

## Goal

Fix the five capacity-probe tests that fail when the host repository contains
`.agentsflower/state/project-models.json` with disabled platforms. Make the
tests create and clean their own deterministic project-model state so the full
suite and integrated gate do not depend on ambient local state. Preserve the
production implementation and strict-routing chain.

## Read first

- `.agentsflower/state/known-issues.md`
- `.agentsflower/tests/test_studio.py`
- `.agentsflower/tools/studio.py`
- `.agentsflower/tasks/T-200-accept-routing-fixture-chain.md`

## Allowed files

- `.agentsflower/tests/test_studio.py`

## Do not touch

- `.agentsflower/tools/`
- `.agentsflower/state/`
- `.agentsflower/tasks/`
- release metadata, external repositories, push, tags, deployment

## Setup

Start from current `main`; do not modify the ambient ignored state file.

## Port

PORT=8927

## Acceptance criteria

- [ ] C-01: The five capacity probe tests pass regardless of ambient project-model state.
- [ ] C-02: The full unittest suite passes in a checkout containing disabled ambient state.
- [ ] C-03: No production code or strict-routing chain changes; worktree is clean with one commit.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result

