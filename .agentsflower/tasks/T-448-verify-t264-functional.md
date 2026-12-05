# T-448: Verify serialized Studio writes (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-264
Independent check: none
Branch: t-448-verify-t264-functional
Worktree: E:/Projects/AgentFlow/worktrees/t-448-verify-t264-functional
Resume: none
Verifies: T-264 @ c90676c918aaff0c1ce37405dcc973fcfc33af57

## Goal

Independently verify T-264 artifact c90676c918aaff0c1ce37405dcc973fcfc33af57 on a real running Studio server.
Recipe (all against a detached checkout of c90676c918aaff0c1ce37405dcc973fcfc33af57, server bound to loopback
port 8946): (1) drive two client threads issuing simultaneous mutating POSTs to /api/capacity/project-toggle for
the same project (and, if reachable, provider add/remove pairs), repeat >= 50 rounds, then read the persisted
state file and assert both writers' effects survive - no lost update; (2) while one thread hammers a mutating
POST, a second thread reads the same state file directly from disk and json.loads every read - every completed
read must parse as one whole valid document (no torn write, no empty file); (3) repeat each single request
serially and confirm response codes/payloads match the un-concurrent behavior; (4) run the task's Checks.
Raw http.client requests, not the developer tests.

## Read first

- `.agentsflower/tasks/T-264-serialized-studio-writes.md` (contract under test, Result at c90676c918aaff0c1ce37405dcc973fcfc33af57)
- `.agentsflower/tools/studio.py` (`_project_write_lock`, `_write_text_atomic`, do_POST mutation endpoints)
- `.agentsflower/tests/test_studio.py` (`TestSerializedStudioWrites`)

## Allowed files

- `.agentsflower/tasks/.runtime/T-448.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of c90676c918aaff0c1ce37405dcc973fcfc33af57)

## Acceptance criteria

- V-01: [functional] real server: two or more simultaneous mutating POSTs to the same state surface (e.g. /api/capacity/project-toggle or provider add/remove) both persist - serialized, no lost update; record the exact requests and final state
- V-02: [functional] a lock-free reader racing a sustained write burst only ever reads complete valid state - every completed read parses as one whole JSON document, never a torn or empty file
- V-03: [functional] single-request write/read behavior unchanged - normal POST/GET semantics, payloads and error codes identical to expectations; endpoint dispatch untouched
- V-04: [functional] suite passes at c90676c918aaff0c1ce37405dcc973fcfc33af57; record pass/fail counts
