# T-254: Jev top-level JSON type safety (F10a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-254-jev-json-type-safety
Worktree: E:/Projects/AgentFlow/worktrees/t-254-jev-json-type-safety
Resume: none

## Goal

`route.py`'s `ask()` parses the Jev API response body and indexes
`d["answers"]` directly. A well-formed HTTP 200 carrying a top-level JSON
type other than an object - a list `[]`, `null`, a bare string/number - or
an object missing `answers` raises TypeError/KeyError that escapes as an
unhandled crash rather than a persisted `failed` assessment with a
diagnosable refusal. Make response-shape handling explicit: validate the
parsed body is a dict with a usable `answers` before indexing; any other
shape becomes a `NoDecision`/persisted failed assessment with a clear,
diagnosable reason - never a traceback, never silently usable evidence.
Keep the existing retry/backoff and timeout behavior unchanged.

## Read first

- `.agentsflower/tools/route.py` (`ask()` near line 312, `NoDecision`,
  `validate_answers`, where assessment status is persisted)
- `.agentsflower/tests/test_route.py` for opener-injection fixtures

## Allowed files

- `.agentsflower/tools/route.py`
- `.agentsflower/tests/test_route.py`

## Do not touch

- `supported_efforts`, option selection math, other tools, state files,
  remotes, pushes, deployment.
- Do not weaken `validate_answers`'s structural checks.

## Acceptance criteria

- [ ] J-01: HTTP 200 with top-level `[]`, `null`, string, or number body ->
  persisted failed assessment (or NoDecision) with a diagnosable reason;
  no uncaught TypeError/KeyError.
- [ ] J-02: HTTP 200 object missing `answers` -> same safe failure path.
- [ ] J-03: A normal well-formed response still routes and persists as
  before (regression guard).
- [ ] J-04: Regression coverage executes nonzero cases using the injected
  opener for each malformed body shape and the healthy one.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_route.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
