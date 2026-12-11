# T-471: Carrier - land T-281's Stage-9 exception closure past the acceptance-flake wall

Role: developer
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: none
Branch: t-471-stage9-exception-carrier
Worktree: E:/Projects/AgentFlow/worktrees/t-471-stage9-exception-carrier
Independent check: none - merge-only carrier of artifact 7d1328add7cbc4a168f00d5eb87f3dbbb5b1e229, verified by the done exact-SHA pair T-469/T-470; the merge may only carry the verified content
Resume: none

## Goal

Successor of T-281. Its artifact 7d1328add7cbc4a168f00d5eb87f3dbbb5b1e229 is complete and pair-verified, and the branch is a direct child of current main: the trial-merge tree is byte-identical to the artifact tree (`0f904a40eeab024285dd94802158adb82faa5ffb`). T-281 verify #1 and #2 both passed the full suite on that exact input; four later acceptance attempts only re-hit documented Windows fixture/environment flakes unrelated to the diff. Project rules say a green whole suite is not repeated without changed input.

Branch from current main, run `git merge --no-ff t-281-stage9-exception-closed`, change nothing else, write the Result. Do not re-implement the verified work. If the merge is not clean, if the merged tree is not exactly `0f904a40eeab024285dd94802158adb82faa5ffb`, or if main has moved unexpectedly, stop with `Outcome: blocked` rather than editing or resolving by hand.

Resumed-attempt note: the correct merge commit 20be6ce3f3cac3d59441a2ff3a64605f81428d4f may already exist from stopped attempt 2. If present, verify it exactly and write the Result; do not amend, rebase, recreate, or otherwise rewrite it. If it is absent, create the merge as instructed above.

## Read first

- `.agentsflower/tasks/T-281-stage9-exception-closed.md` (completed contract + Result - the artifact you inherit)
- `.agentsflower/tasks/T-469-verify-t281-functional.md` and `.agentsflower/tasks/T-470-review-t281.md` (done exact-SHA independent evidence)

## Allowed files

- `.agentsflower/tools/run_task.py`
- `.agentsflower/tests/test_run_task.py`
- `.agentsflower/docs/project-rules.md`

## Do not touch

- Task Files, ledger state, `.agentsflower/state/`, `.agentsflower/tasks/.runtime/`, CHANGELOG.md, `.agentsflower/VERSION`, remotes, pushes, deployment.
- Everything outside the three carried files.

## Acceptance criteria

- [ ] C-01: the branch HEAD is a merge commit whose second parent is 7d1328add7cbc4a168f00d5eb87f3dbbb5b1e229 and whose tree is exactly `0f904a40eeab024285dd94802158adb82faa5ffb`.
- [ ] C-02: the first-parent diff names only the three Allowed files carried from T-281 and their content equals T-281 exactly; nothing else is hand-edited.
- [ ] C-03: the focused Stage-9-exception regression test passes and `git diff --check` is clean.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p test_run_task.py -k test_retired_stage9_exception_entry_cannot_launch`
- `python -c "import subprocess,sys; p=subprocess.check_output(['git','rev-list','--parents','-n','1','HEAD'],text=True).split(); h=p[0] if p else ''; t=subprocess.check_output(['git','rev-parse','HEAD^{tree}'],text=True).strip(); art='20be6ce3f3cac3d59441a2ff3a64605f81428d4f'; src='7d1328add7cbc4a168f00d5eb87f3dbbb5b1e229'; ok=t=='0f904a40eeab024285dd94802158adb82faa5ffb' and (h!=art or (len(p)>=3 and p[2]==src)); print('head',h,'parents',p,'tree',t); sys.exit(0 if ok else 1)"`
- `git diff --check`

## Result
Outcome: completed
Change: 20be6ce3f3cac3d59441a2ff3a64605f81428d4f on t-471-stage9-exception-carrier
Files:
- .agentsflower/tools/run_task.py - carried exactly from the verified T-281 artifact through the merge; no hand edit.
- .agentsflower/tests/test_run_task.py - carried exactly from the verified T-281 artifact through the merge; no hand edit.
- .agentsflower/docs/project-rules.md - carried exactly from the verified T-281 artifact through the merge; no hand edit.
Checks:
- `python -m unittest discover -s .agentsflower/tests -p test_run_task.py -k test_retired_stage9_exception_entry_cannot_launch` -> pass (1 passed / 0 failed)
- `python -c "import subprocess,sys; p=subprocess.check_output(['git','rev-list','--parents','-n','1','HEAD'],text=True).split(); h=p[0] if p else ''; t=subprocess.check_output(['git','rev-parse','HEAD^{tree}'],text=True).strip(); art='20be6ce3f3cac3d59441a2ff3a64605f81428d4f'; src='7d1328add7cbc4a168f00d5eb87f3dbbb5b1e229'; ok=t=='0f904a40eeab024285dd94802158adb82faa5ffb' and (h!=art or (len(p)>=3 and p[2]==src)); print('head',h,'parents',p,'tree',t); sys.exit(0 if ok else 1)"` -> pass (printed head 20be6ce3f3cac3d59441a2ff3a64605f81428d4f, second parent 7d1328add7cbc4a168f00d5eb87f3dbbb5b1e229, and tree 0f904a40eeab024285dd94802158adb82faa5ffb)
- `git diff --check` -> pass
Criteria:
- C-01: pass - HEAD 20be6ce3f3cac3d59441a2ff3a64605f81428d4f is a merge commit whose parents are 7c8363c5cb800b1e7eac1f25282b40140e01f4ac and 7d1328add7cbc4a168f00d5eb87f3dbbb5b1e229; the second parent is the verified artifact and HEAD tree is exactly 0f904a40eeab024285dd94802158adb82faa5ffb.
- C-02: pass - the first-parent diff names exactly `.agentsflower/docs/project-rules.md`, `.agentsflower/tests/test_run_task.py`, and `.agentsflower/tools/run_task.py`; `git diff HEAD 7d1328add7cbc4a168f00d5eb87f3dbbb5b1e229` is empty and the HEAD tree equals the artifact tree, so the carried content equals T-281 exactly with no hand edits.
- C-03: pass - the focused Stage-9-exception regression test passed (1 test, OK) and `git diff --check` exited 0.
Found, not fixed:
- none
Proposed memory updates:
- none

