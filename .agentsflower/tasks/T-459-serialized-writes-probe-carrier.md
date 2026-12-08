# T-459: Carrier - land T-449's serialized-writes probe fix onto the post-T-455 mainline

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: none
Branch: t-459-serialized-writes-probe-carrier
Worktree: E:/Projects/AgentFlow/worktrees/t-459-serialized-writes-probe-carrier
Independent check: none - merge-only carrier of an artifact independently verified by T-452 (review Verdict pass on e77ebae, single-leg acceptance per human Option A 2026-12-06); the merge is conflict-free (verified by merge-tree pre-check) and changes nothing else
Resume: none

## Goal

Successor of T-449: its artifact e77ebaee52389a2b252dfa6461e3d81ccb97ac06
(probe-path stale-state clobber fix on the serialized-writes path) is
complete and review-verified, but its branch predates the ambient TZ-flake
fix T-455 merged to main (3d85ce5) - the full-suite Check runs the branch's
own old test code and can never pass in the worktree. Branch from current
main, `git merge t-449-serialized-studio-writes-probe-fix`, change nothing
else, write the Result. A merge-tree pre-check shows the merge is clean;
if a conflict nevertheless appears, resolve it by keeping the T-449 side's
content for `.agentsflower/tools/studio.py` and
`.agentsflower/tests/test_studio.py` and the mainline side everywhere else.
Reconcile - do not re-implement verified work.

## Read first

- `.agentsflower/tasks/T-449-serialized-studio-writes-probe-fix.md` (rejected contract + Result - the artifact you inherit)

## Allowed files

- `.agentsflower/tools/studio.py`
- `.agentsflower/tests/test_studio.py`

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

- [ ] C-01: the merge commit on `t-459-serialized-studio-writes-probe-carrier` has both parents (mainline start and e77ebae) and carries T-449's studio.py + test_studio.py content exactly; `git diff e77ebae..<merge SHA> -- .agentsflower/tools/studio.py .agentsflower/tests/test_studio.py` is empty.
- [ ] C-02: the merge introduces no change outside T-449's two allowed files beyond what auto-merge produces; nothing hand-edited except a documented conflict resolution.
- [ ] C-03: the full unittest suite passes on the merge SHA (the ambient TZ flake is fixed on this base) and `git diff --check` is clean.

## Checks

- `python -m unittest discover -s .agentsflower/tests` - C-03
- `git diff --check` - C-03

## Result
Outcome: completed
Change: 36560f5 on t-459-serialized-writes-probe-carrier
Files:
- .agentsflower/tools/studio.py - carried T-449's verified content via clean ort auto-merge; no hand edits
- .agentsflower/tests/test_studio.py - carried T-449's verified content via clean ort auto-merge; no hand edits
Checks:
- `python -m unittest discover -s .agentsflower/tests` -> pass (950 ran / 0 failed / 6 skipped)
- `git diff --check` -> pass (clean)
Criteria:
- C-01: pass - 36560f57d2e644417de69f36502b3b9e69c2a052 has parents 3d85ce5 (mainline start) and e77ebae (T-449); `git diff e77ebae..36560f5 -- .agentsflower/tools/studio.py .agentsflower/tests/test_studio.py` is empty
- C-02: pass - `git diff 3d85ce5...36560f5 --stat` touches only the two allowed files; merge was conflict-free, zero hand edits
- C-03: pass - full suite green on the merge SHA, including both mid-probe race tests and the previously-flaky dashboard TZ golden; diff-check clean
Found, not fixed:
- C-01 prose names the branch `t-459-serialized-studio-writes-probe-carrier`; the launcher-created branch (per this file's header) is `t-459-serialized-writes-probe-carrier` - naming typo in the criterion text only
- untracked tool-artifact dir `graft/` present in the worktree; ignored via .git/info/exclude so the worktree reports clean
Proposed memory updates:
- none

