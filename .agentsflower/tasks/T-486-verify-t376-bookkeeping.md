# T-486: Verify Stage-10 release bookkeeping (functional tester)

Role: tester
Tool: devin
Model: swe-2-1-high
Stage: 10
Depends on: T-376
Independent check: none - independent verifier
Verifies: T-376 @ 430b65f27e0579e76f8c747c6ed82d3a87bcd52d

## Goal

Independently verify T-376's Stage-10 release-bookkeeping artifact at exact SHA
`430b65f27e0579e76f8c747c6ed82d3a87bcd52d` in the disposable checkout. The artifact is documentation/bookkeeping-only.
Prove mechanically that the claimed CHANGELOG coverage is complete and honest for the
Stage-10 landed set, that VERSION/README synchronization is real, that the dated
batch-sweep decision is present, and that every cited merge SHA exists and is reachable
from the artifact base.

The artifact commit intentionally does not carry the T-376 Result. Read the current
main Task File `E:/Projects/AgentFlow/code/.agentsflower/tasks/T-376-stage10-release-bookkeeping.md`
for the claims under test; the copy in the artifact checkout is contract text only.

Fixed procedure: inspect the exact commit and its diff read-only; independently enumerate
the relevant first-parent Stage-10 landing merges from the artifact history (the parent
is `683f408e859a4ff15998c35dc57848a60d3199dc`, the current release base); compare that census with the CHANGELOG coverage
index and grouped release entry; validate all cited full SHAs with git plumbing; run the
contract checks; preserve command output, environment facts, census/comparison data and a
concise mechanical validation under `.agentsflower/tasks/.runtime/T-486.evidence/` with
`T-486.*` names. In Result evidence lines, cite only `T-486.*` evidence paths and do not
use bare score-like tokens after `evidence:`.

## Read first

- `.agentsflower/tasks/T-376-stage10-release-bookkeeping.md` (contract under test; Result is in the main folder)
- `CHANGELOG.md` (artifact under test and prior entry format)
- `.agentsflower/VERSION`, `README.md`, `.agentsflower/state/decisions.md` (artifact under test)
- `.agentsflower/docs/project-rules.md` and root `AGENTS.md` (bookkeeping rule)

## Allowed files

- `.agentsflower/tasks/.runtime/T-486.evidence/` (evidence output only; name files `T-486.*`)

## Do not touch

- Git refs, worktrees, branches, product/source files, Task Files other than this task's own Result, state files, ledger rows, remotes, pushes, deployment. Validation is read-only except for `T-486.evidence` and this task's Result.

## Acceptance criteria

- [ ] V-01: [functional] the exact commit is inspectable; its parent is exactly `683f408e859a4ff15998c35dc57848a60d3199dc`; its incremental diff changes only `CHANGELOG.md`, `.agentsflower/VERSION`, `.agentsflower/state/decisions.md`, and the README version badge; no product, test, tool, protocol, runtime, remote or deployment change hides in the artifact.
- [ ] V-02: [functional] the contract checks pass in the exact-SHA checkout: VERSION is exactly one release bump from `2.18.2` to `2.19.0`, the README `version-` badge is synchronized, and `git diff --check` is clean.
- [ ] V-03: [functional] the independent merge census supports the coverage claim: every Stage-10 first-parent landing merge after the `2.18.2` release that touches template-owned files is either covered in the 2.19.0 CHANGELOG entry/index or is explicitly and accurately classified; no landed template-owned change is omitted and no unlanded work is claimed.
- [ ] V-04: [functional] every full merge SHA cited in the coverage index is mechanically validated with git plumbing as an existing merge commit reachable from the artifact history/base; counts and classifications in the Result are supported by preserved command output.
- [ ] V-05: [functional] the CHANGELOG entry contains installed-project migration notes and the dated decisions.md entry records both the batch sweep and the contracts-did-not-carry-bookkeeping deviation; all supporting output and environment facts are preserved under `T-486.evidence`.

## Checks

- `python -c "import re,pathlib; v=pathlib.Path('.agentsflower/VERSION').read_text().strip(); assert 'version-'+v in pathlib.Path('README.md').read_text(encoding='utf-8'), 'README badge out of sync with VERSION'"` - V-02
- `git diff --check` - V-01, V-02

## Result
Outcome: completed
Verdict: pass
Checks:
- `python -c "import re,pathlib; v=pathlib.Path('.agentsflower/VERSION').read_text().strip(); assert 'version-'+v in pathlib.Path('README.md').read_text(encoding='utf-8'), 'README badge out of sync with VERSION'"` -> pass (exit 0)
- `git diff --check` -> pass (exit 0, no output)
Criteria:
- V-01: pass - exact HEAD 430b65f27e0579e76f8c747c6ed82d3a87bcd52d and parent 683f408e859a4ff15998c35dc57848a60d3199dc matched; the incremental diff touched only CHANGELOG.md, .agentsflower/VERSION, .agentsflower/state/decisions.md, and the README badge line. evidence: .agentsflower/tasks/.runtime/T-486.evidence/T-486.environment.txt .agentsflower/tasks/.runtime/T-486.evidence/T-486.diff-summary.txt .agentsflower/tasks/.runtime/T-486.evidence/T-486.content-validation.txt
- V-02: pass - both contract checks exited 0; VERSION changed exactly 2.18.2 -> 2.19.0, the README version-2.19.0 badge is synchronized, and both worktree and commit-range diff checks are clean. evidence: .agentsflower/tasks/.runtime/T-486.evidence/T-486.contract-checks.txt
- V-03: pass - reading the census as first-parent merges after 5fefa738e7096577575a7f9e11c773b658d7e573 (the commit where VERSION became 2.18.2) through the artifact base, and template-owned as installer-owned flow files plus entry points/guides: 68/68 Stage-10 template-relevant landing merges are cited, 0 are missing, and the only uncited merge in the range is Stage-9 T-230, accurately outside the Stage-10 pool. evidence: .agentsflower/tasks/.runtime/T-486.evidence/T-486.merge-census.txt .agentsflower/tasks/.runtime/T-486.evidence/T-486.coverage-comparison.txt
- V-04: pass - 71/71 unique full SHAs cited in the coverage index (68 first-parent landing merges plus 3 carrier-integration merges) exist as merge commits and are ancestors of both the artifact base and HEAD; all 68 parsed task-to-SHA associations matched their merge subjects. evidence: .agentsflower/tasks/.runtime/T-486.evidence/T-486.sha-validation.txt .agentsflower/tasks/.runtime/T-486.evidence/T-486.cited-shas.txt .agentsflower/tasks/.runtime/T-486.evidence/T-486.content-validation.txt
- V-05: pass - the 2.19.0 entry contains installed-project update/migration notes, and the dated 2026-12-11 decision records both the batch sweep and the contracts-did-not-carry-bookkeeping deviation; command output, environment facts, census/comparison data, and checkout-final status are preserved. evidence: .agentsflower/tasks/.runtime/T-486.evidence/T-486.content-validation.txt .agentsflower/tasks/.runtime/T-486.evidence/T-486.environment.txt .agentsflower/tasks/.runtime/T-486.evidence/T-486.final-status.txt
New defects (outside the task):
- none newly found; the developer-disclosed root entrypoint version drift remains outside this task's README-only synchronization criterion
Cannot verify, needs:
- none
Proposed memory updates:
- none
