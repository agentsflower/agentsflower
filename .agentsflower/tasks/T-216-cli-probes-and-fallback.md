# T-216: Verify worker CLI and backup access

Role: developer
Tool: devin
Stage: 9
Depends on: T-215
Independent check: tester
Branch: t-216-cli-probes-and-fallback
Worktree: E:/Projects/AgentFlow/worktrees/t-216-cli-probes-and-fallback
Resume: none

## Goal

Make the pre-launch inference check validate the selected model, effort and safe profile inputs. Give the scheduler an actionable distinction between a capacity wait and an unavailable backend.

## Read first

- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/docs/project-rules.md`
- `.agentsflower/tools/run_task.py`
- `.agentsflower/tools/tick.py`
- `.agentsflower/tools/route.py`

## Allowed files

- `.agentsflower/tools/run_task.py`
- `.agentsflower/tools/tick.py`
- `.agentsflower/tools/route.py`
- `.agentsflower/tools/limit_detection.py`
- `.agentsflower/docs/ai-handoff-protocol.md`
- `.agentsflower/tests/test_run_task.py`
- `.agentsflower/tests/test_routing_scheduler.py`
- `.agentsflower/tests/test_tick.py`
- `GUIDE.md`
- `GUIDE.ru.md`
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

- [ ] A-01: A probe uses the same concrete identity and profile as the worker and recognizes a successful response; an error payload with exit zero fails. Secrets and raw authentication output never appear in recorded evidence.
- [ ] A-02: Classify missing executable, account/model denial, provider hold and slot exhaustion separately. A failed primary can move to an assessed, adequate, unheld backup after its own probe; without one the task records the blocking reason. Slot waits do not bypass limits.
- [ ] A-03: A deterministic fixture covers successful primary, failed primary with eligible backup, and refusal of an unavailable or inadequate backup. Perform a separate live smoke on an authorized CLI when available.
- [ ] A-04: Update VERSION, root version markers, changelog and dated decision as required by project rules. Keep the whole suite green before the commit.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_run_task.py`
- `python -m unittest discover -s .agentsflower/tests -p test_routing_scheduler.py`
- `python -m unittest discover -s .agentsflower/tests -p test_tick.py`
- `git diff --check`

## Result
