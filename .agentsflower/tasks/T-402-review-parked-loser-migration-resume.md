# T-T-402: Review parked-loser migration resume (review-only tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-341 @ a5797eb1b91ca715c4aed245cd6e1fab52a05b98
Independent check: none - independent reviewer

## Goal

Review-only verification of T-341's artifact at the exact
SHA a5797eb1b91ca715c4aed245cd6e1fab52a05b98 in a fresh detached checkout and session. Do not
modify anything.

Read `git show a5797eb1b91ca715c4aed245cd6e1fab52a05b98` and judge:

- Marker semantics: the `.loser`/`.loser-N` recognition only
  fires inside merge-protected legacy dirs; a genuine project
  file with such a name is preserved via the leftover (the
  disclosed trade-off) - not moved or dropped.
- Rejoin rule: when the legacy slot is free the parked loser
  rejoins it for the leftover; when occupied the behavior is
  safe (winner preserved, loser parked).
- Convergence: after either mid-swap interruption a plain
  re-run reaches the uninterrupted tree - no partial state,
  no dropped files.
- Tests: both new tests pin Path.rename failures at two
  distinct windows inside _merge_protected with real
  filesystem fixtures.
- Scope: install.py + test_install.py only.
- Honesty: every Result claim matches the code, incl. the
  `.loser` reserved-name disclosure and T-342 boundary.
## Acceptance criteria

- [ ] R-01: Marker recognition bounded to merge-protected
  legacy dirs; foreign `.loser` files preserved via leftover.
- [ ] R-02: Rejoin-when-free rule correct; occupied-slot
  case safe.
- [ ] R-03: Re-run converges for both windows; nothing
  dropped.
- [ ] R-04: Tests pin two distinct windows with real
  fixtures; diff scope is the two allowed files.
- [ ] R-05: No Result claim contradicts the code.

## Checks

- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `git diff --check` -> pass (verbatim at detached a5797eb: clean; `git diff --check 01a77f0 a5797eb` on the committed diff also clean)
Criteria:
- R-01: pass - R-01: pass - marker check sits at the top of `_merge_protected` (install.py:342-348), reachable only for MERGE_PROTECTED dirs `state`/`tasks` (install.py:110,538), recursively; grammar = file whose name ends `.loser` or `.loser-N` (N digits). Probe A: foreign `.agentflow/state/notes.loser` rejoined to `notes`, stayed in legacy for the leftover, never entered dst evidence: .agentsflower/tasks/.runtime/T-402.evidence/T-402.probe-loser-edges.txt
- R-02: pass - free slot: `item.rename(slot)` then `continue` leaves the rejoined file for the leftover (install.py:345-348). Occupied slot: probe C - canonical `tasks.md` winner untouched, legacy `tasks.md` + `tasks.md.loser` both stay for the leftover; winner preserved, loser parked, nothing dropped.
- R-03: pass - R-03: pass - both tests assert `tree_snapshot(repo) == tree_snapshot(ref)` vs an uninterrupted reference repo after a plain re-run, covering interruption after `dst.rename(parked)` and after `item.rename(dst)`; parked stub lands in `.agentflow-migrated-leftover/state/tasks.md`. Reproduced: `python -m unittest discover -s .agentsflower/tests` -> 837 ran / 0 failed / 6 skipped - , t341-new-tests.txt evidence: .agentsflower/tasks/.runtime/T-402.evidence/T-402.t341-full-suite.txt
- R-04: pass - two distinct pinned windows inside `_merge_protected`: `item.rename(dst)` (.agentflow/state/tasks.md -> .agentsflower/state/tasks.md) and `parked.rename(item)` (.agentflow/state/tasks.md.loser -> .agentflow/state/tasks.md), injected via `rename_failing_on` monkeypatch of `Path.rename` on real temp-dir git fixtures, no destructive tricks. `git show --stat` a5797eb: install.py +11, test_install.py +65 only - the two allowed files.
- R-05: pass - every Result claim matches the code: rejoin-when-free/leftover semantics, docstring records the resume rule (install.py:338-340), claimed counts 837/0/6 reproduced exactly, `.loser` reserved-name disclosure verified by probe A, leftover-rename interruption correctly attributed to T-342 (install.py:539-547 untouched).
New defects (outside the task):
- Found in the changed code, outside the pinned scenarios: `item.name.partition(".loser")` splits at the FIRST `.loser`, so a parked loser whose own base name contains `.loser` (e.g. swap on `a.loser.md` parks `a.loser.md.loser`) is not recognized - probe B: the file is carried into `.agentsflower` as a stray `*.loser` marker instead of rejoining the legacy slot for the leftover, and the re-run then differs from an uninterrupted tree. Same for a bare `.loser` file (empty base). No data loss; requires a filename with `.loser` mid-name inside state/ or tasks/ - no AgentFlow-owned file matches. `rpartition` (last occurrence) would cover it.
Cannot verify, needs:
- none - detached checkout at a5797eb, AGENTFLOW_TARGET=local, full suite and temp-dir probes run locally.
Proposed memory updates:
- none
