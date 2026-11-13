# T-251: Local API response validation (F08c)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-249
Independent check: tester
Branch: t-251-local-api-response-validation
Worktree: E:/Projects/AgentFlow/worktrees/t-251-local-api-response-validation
Resume: none

## Goal

`local_adapter.py` treats HTTP 200 as success without validating the completion body: error payloads or invalid/empty completions must not become ok=True. Validate Ollama and OpenAI-compatible response shapes; genuine successes keep parsing.

## Read first

- `.agentsflower/tools/local_adapter.py` (HTTP request/response path)
- `.agentsflower/tests/test_local_adapter.py`

## Allowed files

- `.agentsflower/tools/local_adapter.py`
- `.agentsflower/tests/test_local_adapter.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] V-01: HTTP 200 with an error payload -> failure result, not ok=True.
- [ ] V-02: HTTP 200 with invalid/empty completion body -> failure result.
- [ ] V-03: Well-formed Ollama and OpenAI-compatible successes parse exactly as before.
- [ ] V-04: Regression coverage executes nonzero malformed-body cases.

## Checks

- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
