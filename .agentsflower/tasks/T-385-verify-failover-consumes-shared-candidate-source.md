# T-T-385: Verify failover consumes shared candidate source (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-355 @ d563328a51b906c73b246ab8ec367fc23026933d
Independent check: none - independent verifier

## Goal

Independently verify T-355's artifact at the exact SHA
`d563328a51b906c73b246ab8ec367fc23026933d` in a fresh detached checkout and session. T-355 switched
`failover.py`'s `resolve_failover_candidate` from the static
FAILOVER_TIERS table to route.shared_failover_candidates
(T-354's single selection source): usable_locally=False
backends are never offered; held/missing candidates are
skipped or reported identically to routing's report; local
zero-cost stays the emergency fallback; FAILOVER_TIERS survives
only as a documented status-display shim. It also rewrote the
two stale TestFailoverProtocol assertions in
test_local_adapter.py for unified selection.

Procedure, fixed: (1) read the diff and Result; (2) run
test_failover.py (14 tests incl. 8 TestSharedFailoverResolution)
and test_local_adapter.py (rewritten TestFailoverProtocol) - all
green; (3) independently drive resolve_failover_candidate: a
catalog where a statically-eligible backend is usable_locally=False
must NOT return it (the old table's answer); a held group must be
skipped; when nothing usable remains the 'wait' report must equal
route.shared_failover_candidates output field-for-field;
(4) confirm no selection logic reads FAILOVER_TIERS (only
get_failover_status / the status printer);
(5) confirm the rewritten TestFailoverProtocol cases compute the
expected candidate FROM the shared result, not hard-coded.
## Acceptance criteria

- [ ] V-01: Selection draws from route.shared_failover_candidates;
  no selection code reads FAILOVER_TIERS.
- [ ] V-02: usable_locally=False backends are never returned -
  demonstrated with the fixture the old table would have served.
- [ ] V-03: Held/missing skipped; 'wait' report identical to the
  shared result's output.
- [ ] V-04: 8 unified-selection cases + rewritten TestFailoverProtocol
  cases execute real unified selection; both files green.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_failover.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_local_adapter.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_failover.py"` -> pass (14 passed / 0 failed; 6 TestFailoverStatus + 8 TestSharedFailoverResolution)
- `python -m unittest discover -s .agentsflower/tests -p "test_local_adapter.py"` -> pass (23 passed / 0 failed, incl. rewritten TestFailoverProtocol)
- `git diff --check` -> pass (clean; detached HEAD d563328a51b906c73b246ab8ec367fc23026933d, worktree clean before and after)
- supplementary: `python -m unittest discover -s .agentsflower/tests` -> pass (811 ran / 0 failed, 6 skipped)
- supplementary: independent driver .agentsflower/tasks/.runtime/T-385.evidence/T-385.drive_failover.py -> 12/12 PASS; output in .agentsflower/tasks/.runtime/T-385.evidence/T-385.drive_failover.out.txt
Criteria:
- V-01: pass - resolve_failover_candidate draws from route.shared_failover_candidates (failover.py:179,186). grep -rn "FAILOVER_TIERS" over all *.py: only failover.py:37 (definition, under a documented-shim comment) and failover.py:126 inside get_failover_status; the status printer in main() only iterates status["tiers"] from get_failover_status. No selection code reads it.
- V-02: pass - driver scenario A1/A2: catalog with statically-eligible codex-remote (no executable -> usable_locally=False, state 'missing'); old FAILOVER_TIERS answer for a devin failure was ('codex','gpt-6.1-sol'); resolve returns devin-backup instead, and with codex the only catalogued option + local offline it returns 'wait' reporting codex 'missing: no codex executable' - never the backend itself. Evidence: .agentsflower/tasks/.runtime/T-385.evidence/T-385.drive_failover.out.txt
- V-03: pass - driver B: hold on quota group 'devin' -> devin-prime skipped, devin-backup serves. Driver C: all groups held + local offline -> 'wait'; reported candidates equal route.shared_failover_candidates output field-for-field on option/tool/model/state/reason/held_until, plus 'excluded' carried through.
- V-04: pass - 8 TestSharedFailoverResolution cases execute unified selection (14/14 green); rewritten TestFailoverProtocol computes the expected candidate live via _first_usable() = first usable_locally non-failed entry of route.shared_failover_candidates(route._config()) - computed FROM the shared result, not hard-coded (verified by reading test_local_adapter.py:207-240). Driver D reproduced this independently against the real catalog: resolve("devin","swe-2-high") returns devin-claude-sonnet-5.5/claude-sonnet-5-5-high = the shared list's first usable candidate after the failed pair.
New defects (outside the task):
- none
Cannot verify, needs:
- nothing
Proposed memory updates:
- none
