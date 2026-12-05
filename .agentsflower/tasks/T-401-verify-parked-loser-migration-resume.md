# T-T-401: Verify parked-loser migration resume (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-341 @ a5797eb1b91ca715c4aed245cd6e1fab52a05b98
Independent check: none - independent verifier

## Goal

Independently verify T-341's artifact at the exact SHA
a5797eb1b91ca715c4aed245cd6e1fab52a05b98 in a fresh detached checkout and session. T-341 made
`_merge_protected` treat a `*.loser`/`*.loser-N` file in the
legacy tree as a canonical loser parked by an unfinished
swap: it rejoins its legacy slot (when free) for the
leftover instead of being carried into `.agentsflower` as a
stray marker file.

Procedure, fixed: (1) read the diff and Result - install.py
and test_install.py only; (2) run test_install.py - green
incl. the two new pinned-injection retry tests;
(3) independently reproduce the parked-loser window: in a
scratch repo drive an interrupted swap so a `.loser` marker
sits in the legacy tree next to the real file, run
`install.py --update`, and confirm the loser rejoins its
legacy slot into `.agentflow-migrated-leftover` (not into
`.agentsflower`) while the populated canonical content wins;
(4) reproduce the loser-return window (winner in place,
loser still parked) and confirm identical convergence;
(5) confirm clean/partial/idempotent behaviors unchanged.
## Acceptance criteria

- [ ] V-01: Parked-loser window + re-run converges; loser
  lands in the leftover, never as a stray marker in
  `.agentsflower`.
- [ ] V-02: Loser-return window + re-run converges; populated
  ledger always wins its canonical slot.
- [ ] V-03: Both new tests drive failures via the pinned
  rename injection at two distinct swap windows.
- [ ] V-04: test_install.py fully green; clean/partial/
  idempotent behaviors unchanged.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"` -> pass (36 passed / 0 failed) - evidence: .agentsflower/tasks/.runtime/T-401.evidence/T-401.check1_test_install.txt
- `git diff --check` -> pass (no output, exit 0) - evidence: .agentsflower/tasks/.runtime/T-401.evidence/T-401.check2_git_diff_check.txt
Criteria:
- V-01: pass - V-01: pass - - independent repro, window A: pinned Path.rename failure on the swap's item->dst rename left the real ledger plus a parked tasks.md.loser stub in .agentflow/state with the canonical slot empty; a real `install.py --update` CLI run converged to a byte-identical tree vs an uninterrupted reference repo, the stub rejoined its legacy slot into .agentflow-migrated-leftover/state/tasks.md, and no *.loser* marker exists under .agentsflower. Negative control: the parent commit's install.py on the same state leaves .agentsflower/state/tasks.md.loser as a stray marker evidence: .agentsflower/tasks/.runtime/T-401.evidence/T-401.repro_output.txt, .agentsflower/tasks/.runtime/T-401.evidence/T-401.repro_negative_output.txt
- V-02: pass - V-02: pass - - window B: pinned failure on the swap's parked->item rename left the populated ledger already canonical and the loser still parked; the --update re-run converged identically to the reference tree and .agentsflower/state/tasks.md holds the stub plus the real ledger row before and after. evidence: .agentsflower/tasks/.runtime/T-401.evidence/T-401.repro_output.txt
- V-03: pass - V-03: pass - - diff a5797eb: test_interrupted_merge_swap_parked_loser_retry pins the rename .agentflow/state/tasks.md -> .agentsflower/state/tasks.md (swap step 2), test_interrupted_merge_swap_loser_return_retry pins .agentflow/state/tasks.md.loser -> .agentflow/state/tasks.md (swap step 3): two distinct mid-swap windows driven through the pinned rename_failing_on monkeypatch of Path.rename, each asserting its on-disk intermediate state before the retry; both windows reproduced independently here. evidence: .agentsflower/tasks/.runtime/T-401.evidence/T-401.repro.py
- V-04: pass - V-04: pass - - 36/36 green incl. test_clean_migration_renames_wholesale, test_partial_migration_real_legacy_state_wins_over_stubs, test_partial_migration_keeps_richer_canonical_state, test_second_install_refused_and_update_is_idempotent and both T-339 interruption tests; also .loser-N rejoin verified on a crafted loser-return window (T-401.repro_negative_output.txt, section C). evidence: .agentsflower/tasks/.runtime/T-401.evidence/T-401.check1_test_install.txt
New defects (outside the task):
- none
Cannot verify, needs:
- none
Proposed memory updates:
- none
