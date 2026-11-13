# T-345: Studio Origin enforcement (F15a, decomposed)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-344, T-265
Independent check: tester
Branch: t-345-studio-origin-enforcement
Worktree: E:/Projects/AgentFlow/worktrees/t-345-studio-origin-enforcement
Resume: none

## Goal

Leaf of T-265 (Jev Hard 1.77 -> decomposed: T-345 + T-346).
`StudioHandler` accepts POSTs with no Origin validation (studio.py
~lines 3838-3847): any website can drive-by CSRF the local API.

This leaf: enforce Origin policy on the mutating surface. A request
carrying an Origin that is not the Studio's own loopback origin must be
refused BEFORE the handler mutates anything, with a diagnosable refusal
status/message. Requests without an Origin header (curl/local tools)
and requests from the Studio's own origin keep working exactly as
before - do not break the existing non-browser local workflow.

Host-header enforcement and CORS header tightening belong to T-346 -
do not touch them here except where the Origin check must coexist.

## Read first

- `.agentsflower/tools/studio.py` StudioHandler: do_GET/do_POST dispatch,
  how Origin is (not) checked (~3838-3847)
- `.agentsflower/tests/test_studio.py` for handler fixtures

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

## Do not touch

- Host-header policy and CORS header values (T-346); endpoint
  semantics/payloads for allowed requests; the 127.0.0.1 bind; frontend
  files; other tools; state files.

## Acceptance criteria

- [ ] O-01: A POST with a foreign Origin -> refused before any mutation,
  with a diagnosable refusal status/message.
- [ ] O-02: A POST/GET from the Studio's own loopback origin and
  requests without an Origin header work exactly as before.
- [ ] O-03: Regression coverage executes a nonzero foreign-Origin
  refusal case plus a same-origin/no-Origin acceptance case.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
