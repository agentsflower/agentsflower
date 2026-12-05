# T-T-395: Verify interrupted-migration resume (functional tester)

Role: tester
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Verifies: T-339 @ 1ae978a865928deac227778192ea18c2fa45da83
Independent check: none - independent verifier

## Goal

Independently verify T-339's artifact at the exact SHA
`1ae978a865928deac227778192ea18c2fa45da83` in a fresh detached
checkout and session. T-339 made a docs-less `.agentflow`
remnant next to `.agentsflower` read as an interrupted
migration: `migrating` uses `.agentflow` dir presence plus
existing canonical, `installed` accepts either layout's
protocol doc, and on resume the uncommitted-changes check
looks at the canonical side while ignoring the migration's
own churn (untracked moved-in files, merge-protected swaps).

Procedure, fixed: (1) read the diff and Result - install.py
plus test_install.py only; (2) run test_install.py - all
green including the three new pinned-injection retry tests;
(3) independently reproduce the pre-fix failure shape: build
a scratch repo with a populated legacy `.agentflow` (state/
tasks.md, a T-NNN task file), simulate interruption mid
merge-loop (rename the first top-level items, leave
`.agentflow/tasks` behind), then run `install.py --update`
and confirm it resumes the merge instead of refusing on
uncommitted changes - the populated legacy state/tasks must
land in `.agentsflower`, losers in `.agentflow-migrated-leftover`;
(4) reproduce interruption at the wholesale rename step and
confirm a plain re-run converges to the uninterrupted tree;
(5) confirm clean first-run, partial-migration, and
second-install-refused behavior is unchanged.
## Acceptance criteria

- [ ] V-01: Mid-merge-loop interruption + re-run converges;
  populated legacy state/tasks reach `.agentsflower`; losers in
  `.agentflow-migrated-leftover`.
- [ ] V-02: Wholesale-rename interruption + re-run converges to
  the uninterrupted reference tree.
- [ ] V-03: The three new tests drive the failure via pinned
  Path.rename injection, not happy paths.
- [ ] V-04: Clean/partial/idempotent-install behavior
  unchanged; test_install.py fully green.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"`
- `git diff --check`

## Result
Outcome: completed
Verdict: pass
Checked at 1ae978a865928deac227778192ea18c2fa45da83 in detached worktree E:\Projects\AgentFlow\worktrees\t-339-migration-interrupt-merge.t-395; nothing in it changed (git status clean).
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"` -> pass (34 passed / 0 failed)
- `git diff --check` -> pass (clean)
Independent reproduction (driver + log saved):
- `.agentsflower/tasks/.runtime/T-395.evidence/T-395.verify_repro.py`
- `.agentsflower/tasks/.runtime/T-395.evidence/T-395.verify_repro.log` - 20/20 checks pass
Criteria:
- V-01: pass - injected Path.rename failure mid merge-loop left the remnant behind while docs already moved; a plain update re-run resumed the merge, the final tree equals an uninterrupted reference byte-for-byte, the populated ledger, decisions, session-log and task file landed in the canonical dir, and parked stub losers sit in the migrated-leftover dir. The same scenario on the parent commit refuses with uncommitted-changes and orphans the remnant - the pre-fix failure shape is real and removed. evidence: .agentsflower/tasks/.runtime/T-395.evidence/T-395.verify_repro.log
- V-02: pass - injected failure on the wholesale rename leaves no partial canonical dir and the legacy dir untouched; re-run converges to the uninterrupted reference tree; populated ledger and task file land. evidence: .agentsflower/tasks/.runtime/T-395.evidence/T-395.verify_repro.log
- V-03: pass - the rename_failing_on fixture monkeypatches Path.rename to raise on one matching call; all three new tests inject it, observe the partial state, then assert convergence against a reference repo. Failure-driven, not happy paths. evidence: .agentsflower/tasks/.runtime/T-395.evidence/T-395.verify_repro.log
- V-04: pass - all 34 tests green including the pre-existing clean-migration, partial-migration and second-install-refused tests; the repro log behaviors section independently confirms clean first-run, second plain install refused, update idempotent no-op, plain install over legacy refused, and both-layouts ambiguity refusal all unchanged. evidence: .agentsflower/tasks/.runtime/T-395.evidence/T-395.verify_repro.log
New defects (outside the task):
- none observed
Cannot verify, needs:
- nothing
Proposed memory updates:
- none (T-339's Result already proposes the known-issues entry; confirmed accurate by this reproduction)
