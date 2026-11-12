# T-250: CLI JSON error in Studio chat (F08b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-249
Independent check: tester
Branch: t-250-cli-json-error-studio-chat
Worktree: E:/Projects/AgentFlow/worktrees/t-250-cli-json-error-studio-chat
Resume: none

## Goal

`execute_chat_query` treats a worker CLI exiting 0 with a JSON error payload as success. Parse the CLI's JSON result: an `error`/failure field must surface as a chat error in history even when the process exit code is 0.

## Read first

- `.agentsflower/tools/studio.py` (`execute_chat_query` result handling)
- `.agentsflower/tests/test_studio.py`

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] J-01: CLI exit 0 + JSON error payload records an error in chat history.
- [ ] J-02: Genuine success payloads (and non-JSON output handling) unchanged.
- [ ] J-03: Malformed/empty CLI output falls into a defined error path, not silent success.
- [ ] J-04: Regression coverage executes nonzero error-payload cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
