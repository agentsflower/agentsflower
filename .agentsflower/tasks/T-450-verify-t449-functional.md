# T-450: Verify serialized Studio writes incl. probe paths (functional tester)

Role: tester
Tool: devin
Model: swe-2-max
Stage: 10
Depends on: T-449
Independent check: none
Branch: t-450-verify-t449-functional
Worktree: E:/Projects/AgentFlow/worktrees/t-450-verify-t449-functional
Resume: none
Verifies: T-449 @ e77ebaee52389a2b252dfa6461e3d81ccb97ac06

## Goal

Independently verify T-449 artifact e77ebaee52389a2b252dfa6461e3d81ccb97ac06 on a real running Studio server.
Recipe (all against a detached checkout of e77ebaee52389a2b252dfa6461e3d81ccb97ac06, server bound to loopback
port 8950): (1) drive a real mutating POST (e.g. /api/capacity/project-toggle) while a provider/capacity probe is
in flight - gate the probe so the mutation commits first, then let the probe save; assert the mutation survives
and the probe's own fields land; (2) drive two client threads issuing simultaneous mutating POSTs to the same
state surface, >= 50 rounds, assert no lost update; (3) a lock-free reader racing a sustained write burst must
parse every completed read as one whole valid JSON; (4) repeat single requests serially - codes/payloads match
un-concurrent behavior; (5) run the task's Checks. Raw http.client requests, not the developer tests.

## Read first

- `.agentsflower/tasks/T-449-serialized-studio-writes-probe-fix.md` (contract under test, Result at e77ebaee52389a2b252dfa6461e3d81ccb97ac06)
- `.agentsflower/tasks/T-447-review-t264.md` (the R-01 finding this fixes)
- `.agentsflower/tools/studio.py` (`_project_write_lock`, `_write_text_atomic`, `_provider_probe`, `probe_capacity`)
- `.agentsflower/tests/test_studio.py` (`TestSerializedStudioWrites`)

## Allowed files

- `.agentsflower/tasks/.runtime/T-450.evidence/` (evidence output only; name files `T-450.*`)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_studio.py"` (in a checkout of e77ebaee52389a2b252dfa6461e3d81ccb97ac06)

## Acceptance criteria

- V-01: [functional] real server: a mutating POST committed while a provider/capacity probe is in flight is not reverted by the probe's later save; the probe's own fields (models/reachable) still land; record requests and the final state
- V-02: [functional] real server: simultaneous mutating POSTs to the same state surface serialize - both persist, no lost update
- V-03: [functional] a lock-free reader racing a sustained write burst only ever reads complete valid state
- V-04: [functional] single-request write/read behavior unchanged - normal POST/GET semantics, payloads, error codes
- V-05: [functional] suite passes at e77ebaee52389a2b252dfa6461e3d81ccb97ac06; record pass/fail counts
