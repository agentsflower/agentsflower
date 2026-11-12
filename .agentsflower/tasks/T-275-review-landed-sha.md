# T-275: Verify the landed SHA (F21a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-275-review-landed-sha
Worktree: E:/Projects/AgentFlow/worktrees/t-275-review-landed-sha
Resume: none

## Goal

`gate.py verify` accepts `Independent check: none - <reason>` on a
developer task with NO verification at all. That's correct for pure
machinery tasks, but a merge/carrier task can abuse it: a carrier that
resolves real conflicts lands a NEW artifact (content differs from the
verified commit it references) while inheriting the old pass - an
unverified conflict resolution reaches main.

Requirement, pinned: in the `none` branch of the independent-check
evaluation (`ind.startswith("none")` ~line 834), when the `none` reason
references another task id (`none - T-NNN` form), require BOTH:
(a) the referenced task is `done`; and
(b) the carrier's branch diff vs the referenced artifact is empty for
the carrier's own changed paths. Concrete check: the referenced task's
Result `Change` sha is its verified artifact; compute
`git diff --name-only <refSha>..<branch>` and
`git diff --name-only <main>...<branch>` - every path the carrier changed
must already be covered by the referenced artifact's own
`main...<refSha>` change set, AND `git diff <refSha>..<branch> -- <those
paths>` must be empty (the carrier only carries, never edits). Simpler
equivalent implementation is acceptable if it answers the same question.
Non-equivalent -> bad: "merge resolution differs from the verified
artifact: needs a fresh independent check (Independent check: tester)".
A bare `none` (no task ref) keeps today's rule. `accept.py` untouched
unless the flag must surface there too.

## Read first

- `.agentsflower/tools/gate.py` (evaluate()'s independent-check block
  ~line 827-836, parse_shas, ledger_rows, `git` helper, integrated_problems)
- `.agentsflower/tools/accept.py` (how verify gates merge - reference)
- `.agentsflower/tests/test_done_gate.py` / `test_accept.py` for fixtures

## Allowed files

- `.agentsflower/tools/gate.py`
- `.agentsflower/tools/accept.py` (only if the failure must also surface
  at accept time - flag in the Result if used)
- `.agentsflower/tests/test_done_gate.py`
- `.agentsflower/tests/test_accept.py`

## Do not touch

- Other tools, task files, state files, remotes, pushes, deployment.
- The `tester` verification path - it already binds exact SHAs.

## Acceptance criteria

- [ ] V-01: A carrier with `Independent check: none - T-NNN` whose
  referenced task is done and whose merge result is content-equivalent
  passes verify as before.
- [ ] V-02: A carrier whose conflict resolution produces content NOT in
  the verified artifact fails verify with a diagnosable reason naming
  the needed fresh check.
- [ ] V-03: A `none - <plain reason>` without a task ref keeps current
  behavior (no regression for machinery tasks).
- [ ] V-04: A `none - T-NNN` whose referenced task is NOT done fails.
- [ ] V-05: Regression coverage executes nonzero cases for V-01..V-04.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_done_gate.py"`
- `python -m unittest discover -s .agentsflower/tests -p "test_accept.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
