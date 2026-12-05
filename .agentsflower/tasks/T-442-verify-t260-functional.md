# T-442: Verify graft analysis status (functional tester)

Role: tester
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-260
Independent check: none
Branch: t-442-verify-t260-functional
Worktree: E:/Projects/AgentFlow/worktrees/t-442-verify-t260-functional
Resume: none
Verifies: T-260 @ 952149fd81e5a06448426305e76fa92dcadc2c82

## Goal

Independently verify T-260 artifact 952149fd81e5a06448426305e76fa92dcadc2c82 in a detached checkout: drive the
real graft commands and the Studio blast-radius path so a missing/erroring graft
produces a distinct unavailable/error status (never an empty-but-healthy result),
a genuinely empty analysis still reports empty, and Studio's fallback is labelled
as fallback. Do not just re-run the developer tests - induce missing/error graft
states yourself (e.g. absent binary, failing stub, non-JSON output).

## Read first

- `.agentsflower/tasks/T-260-graft-analysis-status.md` (contract under test, Result at 952149fd81e5a06448426305e76fa92dcadc2c82)
- `.agentsflower/tools/graft.py` (_cmd_status, graft_blast_radius_detailed)
- `.agentsflower/tools/studio.py` (compute_conversation_blast_radius)

## Allowed files

- `.agentsflower/tasks/.runtime/T-442.evidence/` (evidence output only)

## Checks

- `python -m unittest discover -s .agentsflower/tests` (in a checkout of 952149fd81e5a06448426305e76fa92dcadc2c82)

## Acceptance criteria

- V-01: [functional] missing/erroring graft yields unavailable/error status with error text on at least two independent surfaces (CLI command and studio blast payload) - never indistinguishable empty
- V-02: [functional] a genuinely empty graft analysis still reports empty/ok and keeps engine 'graft-ast'
- V-03: [functional] Studio fallback is labelled (engine 'heuristic-fallback', graft_status/graft_error, fallback_files, synthesize summary text) for both unavailable and error cases
- V-04: [functional] suite passes at 952149fd81e5a06448426305e76fa92dcadc2c82; record pass/fail counts

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (942 ran / 0 failed / 6 skipped, exit 0, 645.8s; log .agentsflower/tasks/.runtime/T-442.evidence/T-442.v04-unittest-suite.log)
Criteria:
- V-01: pass - induced states myself (controlled PATH/APPDATA + stub graft.cmd binaries, no mocks): missing binary -> 'unavailable' + error text on both surfaces (CLI `graft.py impact` prints '[graft error] graft is not installed and npm is not found in PATH' exit 1; studio payload graft_status 'unavailable' + graft_error); erroring stub (exit 3 + stderr) -> 'error' + text (CLI exit 3, graft_impact/detailed 'error', studio graft_status 'error'); exit-0 non-JSON stub -> 'error' 'graft returned non-JSON output' on module + studio. Never an 'empty'/'ok' result. Evidence: .agentsflower/tasks/.runtime/T-442.evidence/T-442.v01-missing-binary.log, .agentsflower/tasks/.runtime/T-442.evidence/T-442.v01-erroring-stub.log, .agentsflower/tasks/.runtime/T-442.evidence/T-442.v01-nonjson-stub.log
- V-02: pass - stub returning exit 0 + '{}' -> graft_impact + graft_blast_radius_detailed status 'empty', ok=true, error=null; studio payload keeps engine 'graft-ast', graft_status 'empty', graft_error null. Evidence: .agentsflower/tasks/.runtime/T-442.evidence/T-442.v02-genuinely-empty.log
- V-03: pass - for both unavailable and error: engine 'heuristic-fallback', graft_status/graft_error populated; synthesize summary 'Synthesized 2 atomic task contracts across 2 stages with heuristic fallback blast radius (graft: unavailable)' and '(graft: error)'. fallback_files present in the payload (empty when heuristics resolve files; populated with injected defaults .agentsflower/tools/studio.py + .agentsflower/tests/test_studio.py when nothing resolves). Evidence: .agentsflower/tasks/.runtime/T-442.evidence/T-442.v01-missing-binary.log, .agentsflower/tasks/.runtime/T-442.evidence/T-442.v01-erroring-stub.log
- V-04: pass - suite at detached HEAD 952149fd81e5a06448426305e76fa92dcadc2c82: Ran 942 tests, OK (skipped=6), exit 0. Evidence: .agentsflower/tasks/.runtime/T-442.evidence/T-442.v04-unittest-suite.log
New defects (outside the task):
- Edge observation: when the conversation text resolves zero blast targets, graft is never invoked and the studio payload reports graft_status 'empty' + engine 'graft-ast' even with graft absent (see missing-binary evidence, second blast block). Defensible as 'nothing to analyze', but a consumer cannot distinguish absent-graft from healthy-empty on that path.
- Minor: `graft.py impact` mirrors the graft subprocess exit code, so an exit-0 graft printing non-JSON exits 0 at CLI level while the module status is 'error'; the status distinction lives in the dict/studio payload only (non-JSON stub CLI_EXIT=0).
Cannot verify, needs:
- (nothing blocked)
Proposed memory updates:
- (none)
