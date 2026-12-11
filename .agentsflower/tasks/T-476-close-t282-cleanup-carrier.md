# T-476: Carrier - close T-282 cleanup evidence past the acceptance-flake wall

Role: developer
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: none
Branch: t-476-close-t282-cleanup-carrier
Worktree: E:/Projects/AgentFlow/worktrees/t-476-close-t282-cleanup-carrier
Independent check: none - T-474 T-475; the exact-SHA pair already verified the relocated cleanup artifact, and this closure carrier adds no content
Resume: none

## Goal

Successor of T-282. The cleanup artifact
`7bdfbf8afe0d454643abc97a37acd462f8bee500` is already merged on main and is
pair-verified by the done exact-SHA testers T-474 and T-475. T-282 verify #3 and
verify #4 both passed the full suite (965 tests) plus `git diff --check` on that
same artifact input. Two `accept.py` integrated-check attempts then re-hit only
the documented Windows acceptance-flake wall: a Studio temp-tree scan/HTTP hang,
WinError 10053, and temp-fixture race errors. Project rules say not to repeat a
green whole suite without changed input and to use relevant scoped acceptance
commands.

This is a closure carrier, not reimplementation and not a license to edit the
evidence. Branch from current main, change no files, inspect the committed
artifact and evidence read-only, and write the Result naming the carrier branch
HEAD in `Change:`. Do not commit anything. If the T-282 artifact is not an
ancestor of the carrier HEAD, if the six evidence files differ from the artifact,
or if their machine-readable post-validation is not pass, stop with
`Outcome: blocked` and say exactly what diverged.

## Read first

- `.agentsflower/tasks/T-282-completed-artifact-cleanup.md` (completed contract and Result being carried)
- `.agentsflower/tasks/T-474-verify-t282-cleanup.md` and `.agentsflower/tasks/T-475-review-t282-cleanup.md` (done exact-SHA independent evidence)
- `.agentsflower/state/known-issues.md` (2026-12-09 acceptance-flake wall entry)
- `.agentsflower/tasks/.runtime/T-282.evidence/T-282.post-validation.json` (committed machine-readable cleanup validation)

## Allowed files

- nothing (closure carrier; no file may be changed)

## Do not touch

- Product code, tests, documents, Task Files, ledger state, `.agentsflower/state/`, `.agentsflower/tasks/.runtime/`, remotes, pushes, deployment.
- The six carried evidence files; they are inspected read-only, never corrected or rewritten.

## Acceptance criteria

- [ ] C-01: the carrier branch HEAD has T-282 artifact `7bdfbf8afe0d454643abc97a37acd462f8bee500` as an ancestor and introduces no file diff from its merge-base with main; the Result names that exact carrier HEAD in `Change:`.
- [ ] C-02: the six committed T-282 evidence files are byte-for-byte the same in the artifact and carrier HEAD (comparison by Git object/content, not line-ending-normalized working-copy accidents), and no evidence file was edited or regenerated.
- [ ] C-03: the committed post-validation JSON parses and records overall pass, and the Result precisely cites the already-done T-474/T-475 exact-SHA verification pair rather than claiming a fresh independent review.

## Checks

- `git merge-base --is-ancestor 7bdfbf8afe0d454643abc97a37acd462f8bee500 HEAD`
- `git diff --exit-code 7bdfbf8afe0d454643abc97a37acd462f8bee500 HEAD -- .agentsflower/tasks/.runtime/T-282.evidence`
- `python -c "import json; p='.agentsflower/tasks/.runtime/T-282.evidence/T-282.post-validation.json'; d=json.load(open(p,encoding='utf-8')); print('post-validation pass:',d.get('pass')); raise SystemExit(0 if d.get('pass') is True else 1)"`
- `git diff --check`

## Result
Outcome: completed
Change: 5ec419975be6fab059f6827fa839c7997af96dd7 on t-476-close-t282-cleanup-carrier
Files:
- none - closure carrier; no file was changed and no commit was created.
Checks:
- `git merge-base --is-ancestor 7bdfbf8afe0d454643abc97a37acd462f8bee500 HEAD` -> pass (exit 0)
- `git diff --exit-code 7bdfbf8afe0d454643abc97a37acd462f8bee500 HEAD -- .agentsflower/tasks/.runtime/T-282.evidence` -> pass (exit 0)
- `python -c "import json; p='.agentsflower/tasks/.runtime/T-282.evidence/T-282.post-validation.json'; d=json.load(open(p,encoding='utf-8')); print('post-validation pass:',d.get('pass')); raise SystemExit(0 if d.get('pass') is True else 1)"` -> pass (exit 0; output `post-validation pass: True`)
- `git diff --check` -> pass (exit 0)
Criteria:
- C-01: pass - carrier HEAD 5ec419975be6fab059f6827fa839c7997af96dd7 is on branch t-476-close-t282-cleanup-carrier; artifact 7bdfbf8afe0d454643abc97a37acd462f8bee500 is its ancestor; `git merge-base HEAD main` is 5ec419975be6fab059f6827fa839c7997af96dd7 and `git diff --exit-code 5ec419975be6fab059f6827fa839c7997af96dd7 HEAD --` is clean, so the carrier introduces no file diff from its merge-base with main.
- C-02: pass - Git object comparison at the artifact and carrier HEAD matched byte-for-byte for all six carried files: inventory JSON blob b51eeaf5178cd69daedb166ee161468761e20624, inventory Markdown blob 4d13ae1e9a41a2f6ec29cae84c19f7ab040f95c1, removal-actions JSON blob 41a3b01955d842f24274d3c3996f293cdbd97b6b, removal-summary Markdown blob 43309349dafa725a9112b03b21c77adab56301a3, pool-status JSON blob 8fe830782cf28b455d15aa3e4cfa3eaefc548355, and post-validation JSON blob 89e5198a6c9ec05fa50ae4436c3548fa9dfa3509. No evidence file was edited or regenerated.
- C-03: pass - the committed post-validation JSON parses with `pass: true` and 11/11 validation checks true. Ledger rows T-474 and T-475 are done for T-282 @ 7bdfbf8afe0d454643abc97a37acd462f8bee500; T-474 is the exact-SHA functional verification with Verdict pass and T-475 is the exact-SHA review verification with Verdict pass. This carrier cites that completed pair and claims no fresh independent review.
Found, not fixed:
- none
Proposed memory updates:
- none
