# T-365: Review watchdog descendant-kill fix (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-351 @ 1b66414aa4a3aff45cacefad9bbe505f0624e365
Independent check: none - independent reviewer

## Goal

Review-only verification of T-351's artifact at the exact SHA
`1b66414aa4a3aff45cacefad9bbe505f0624e365` in a fresh detached
checkout and session. Do not modify anything - review the fix for
correctness, safety and honesty.

Read the diff `git show 1b66414aa4a3aff45cacefad9bbe505f0624e365`
plus T-350's diagnosis
(`.agentsflower/tasks/T-350-watchdog-kill-diagnosis.md` Result and
`.agentsflower/tasks/.runtime/T-350.evidence/`), and judge
mechanically:

- Does the rescan actually close the diagnosed escape: a
  descendant missed by the pre-kill `managed_tree` snapshot that
  still has a ppid link to a RECORDED member (or the root) is
  found after `taskkill /T`? Trace the code path.
- Identity safety: the kill decision requires a measurable
  `pid_start` AND start >= the recorded ancestor bound (or
  equivalent); anything else is never killed and lands in the
  managed record for `leftover_processes`. Check the bound logic
  - is the comparison the right direction, per-recorded-member?
- Bounds: every taskkill under `KILL_TIMEOUT`; settle sleep +
  single pass; no unbounded wait introduced.
- The documented residual blind spot (stray under a dead
  never-recorded intermediate still escapes) - is that honestly
  disclosed, and does the Result's own "Found, not fixed" match
  the contract's guarantee wording?
- POSIX branch untouched; `fake-devin --version` fix correct.
- The two new tests assert the claimed behaviors (read the
  asserts).
- Any Result claim overstated vs the code.

## Acceptance criteria

- [ ] R-01: Rescan reaches post-snapshot escapees via ppid links
  through recorded members; the mechanism matches T-350's
  diagnosis.
- [ ] R-02: Kill guard is correct and conservative - no path can
  kill an unconfirmable or pre-existing process.
- [ ] R-03: KILL_TIMEOUT bounds preserved; no unbounded waits.
- [ ] R-04: POSIX untouched; fixture hardening correct; new tests
  assert real behavior.
- [ ] R-05: Residual blind spot disclosed honestly; no Result
  claim contradicts the code.

## Checks

- `git diff --check`

## Result
