# T-463: Carrier - land T-446's integrated-check Setup links onto the post-T-455 mainline

Role: developer
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: none
Branch: t-463-integrated-check-setup-carrier
Worktree: E:/Projects/AgentFlow/worktrees/t-463-integrated-check-setup-carrier
Independent check: none - merge-only carrier of an artifact verified by the full pair T-453 (functional) + T-454 (review), both Verdict pass on 510c07b; the merge is conflict-free (verified by merge-tree pre-check) and changes nothing else
Resume: none

## Goal

Successor of T-446: its artifact 510c07b6e969049e58cb7c639971a2263f2b3b98
(integrated check applies `- link:` Setup entries in trial-merge trees) is
complete and pair-verified, but its branch predates the ambient TZ-flake fix
T-455 merged to main - the full-suite Check runs the branch's own old test
code and the documented ambient flake can never pass in the worktree (T-454's
run at this exact SHA recorded it as the sole failure). Branch from current
main, `git merge t-446-integrated-check-setup-links`, change nothing else,
write the Result. A merge-tree pre-check shows the merge is clean; if a
conflict nevertheless appears, resolve it by keeping the T-446 side's content
for `.agentsflower/tools/gate.py` and `.agentsflower/tests/test_gate.py` and
the mainline side everywhere else. Reconcile - do not re-implement verified
work.

## Read first

- `.agentsflower/tasks/T-446-integrated-check-setup-links.md` (blocked contract + Result - the artifact you inherit)

## Allowed files

- `.agentsflower/tools/gate.py`
- `.agentsflower/tests/test_gate.py`

## Do not touch

- Task Files, ledger state, `.agentsflower/state/`, `questions.md`, `.agentsflower/tasks/.runtime/`
- Everything else: other tools, CHANGELOG.md, `.agentsflower/VERSION`, remotes, pushes

## Setup

nothing

## Port

nothing

## Rebuild together

nothing

## Acceptance criteria

- [ ] C-01: the merge commit on `t-463-integrated-check-setup-carrier` has both parents (mainline start and 510c07b) and carries T-446's gate.py + test_gate.py content exactly; `git diff 510c07b..<merge SHA> -- .agentsflower/tools/gate.py .agentsflower/tests/test_gate.py` is empty.
- [ ] C-02: the merge introduces no change outside T-446's two allowed files beyond what auto-merge produces; nothing hand-edited except a documented conflict resolution.
- [ ] C-03: the full unittest suite passes on the merge SHA (the ambient TZ flake is fixed on this base) and `git diff --check` is clean.

## Checks

- `python -m unittest discover -s .agentsflower/tests` - C-03
- `git diff --check` - C-03

## Result
Outcome: completed
Change: db6655b35d5030dbee84fd68dad25dae312ae4b6 on t-463-integrated-check-setup-carrier
Files:
- .agentsflower/tools/gate.py - carried exactly from 510c07b6e969049e58cb7c639971a2263f2b3b98 by the clean auto-merge; no hand edit.
- .agentsflower/tests/test_gate.py - carried exactly from 510c07b6e969049e58cb7c639971a2263f2b3b98 by the clean auto-merge; no hand edit.
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (961 run / 0 failed / 6 skipped)
- `git diff --check` -> pass (no output)
Criteria:
- C-01: pass - merge commit db6655b35d5030dbee84fd68dad25dae312ae4b6 has parents 03cec3b7564a37d6fc84980bbb8bbb0a92158ed5 (mainline start) and 510c07b6e969049e58cb7c639971a2263f2b3b98; `git diff 510c07b..db6655b -- .agentsflower/tools/gate.py .agentsflower/tests/test_gate.py` is empty. evidence: .agentsflower/tools/gate.py .agentsflower/tests/test_gate.py
- C-02: pass - the first-parent diff names only the two allowed files; the merge-tree pre-check exited 0, the ort auto-merge was clean, and no conflict resolution or hand edit was needed. evidence: .agentsflower/tools/gate.py .agentsflower/tests/test_gate.py
- C-03: pass - the full suite passed on the merge SHA with 961 run, 0 failed and 6 skipped; `git diff --check` exited 0 with no output, and the committed first-parent diff also passed `git diff --check HEAD^ HEAD`. evidence: .agentsflower/tests/test_gate.py
Found, not fixed:
- none
Proposed memory updates:
- none

