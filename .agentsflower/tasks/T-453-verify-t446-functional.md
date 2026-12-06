# T-453: Verify integrated-check Setup links (functional tester)

Role: tester
Tool: devin
Model: swe-2-max
Stage: 10
Depends on: T-446
Independent check: none
Branch: t-453-verify-t446-functional
Worktree: E:/Projects/AgentFlow/worktrees/t-453-verify-t446-functional
Resume: none
Verifies: T-446 @ 510c07b6e969049e58cb7c639971a2263f2b3b98

## Goal

Independently verify T-446 artifact 510c07b6e969049e58cb7c639971a2263f2b3b98 end
to end: the integrated check must materialize `## Setup: - link:` junctions inside
detached trial-merge trees. In the disposable checkout of that SHA, build your own
driver (own fixture repo + `gate.py done` invocation, the `new_repo`/
`install_tools`/`start_attempt`/`dev_result` fixture shape already in
test_gate.py is the recipe - do not just re-run the developer's test methods):
(1) a fixture task declaring `- link: dep/assets` whose target exists only in the
main folder (gitignored, node_modules shape) and whose Checks read a marker file
inside the linked dir - `gate.py done` must exit 0 only when the junction is
materialized in the trial tree; prove discrimination by running the same fixture
against the pre-fix gate (parent SHA 510c07b^) where it must fail the integrated
check; (2) after each run confirm the main-folder link target is fully intact -
no follow-through deletion (the 2.11.4 hazard); (3) cover the failing-check path
too: a fixture task whose Checks fail must still leave the target intact (the
base_failing path also materializes and unlinks); (4) run the task's Checks in the
checkout. Drive the real `gate.py` CLI against the fixture, assert on real
filesystem state.

## Read first

- `.agentsflower/tasks/T-446-integrated-check-setup-links.md` (contract under test, Result at 510c07b6e969049e58cb7c639971a2263f2b3b98)
- `.agentsflower/tools/gate.py` (`detached_trees`, `integrated_problems`, `base_failing`, `setup_links`, `make_link`/`remove_link` equivalents)
- `.agentsflower/tools/run_task.py` (`make_link` junction semantics the gate mirrors)
- `.agentsflower/tests/test_gate.py` (`IntegratedSetupLinkTests`, `Base` fixture helpers)

## Allowed files

- `.agentsflower/tasks/.runtime/T-453.evidence/` (evidence output only; name files `T-453.*`)

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_gate.py"` (in a checkout of 510c07b6e969049e58cb7c639971a2263f2b3b98)

## Acceptance criteria

- V-01: [functional] `gate.py done` on a fixture task with a `- link:` setup passes the integrated check where the Checks observe the linked resource - record the command, exit code, and filesystem observation
- V-02: [functional] discrimination: the identical fixture against the pre-fix gate (510c07b^) fails the integrated check the way the field report described - record both outcomes
- V-03: [functional] after each run (passing and failing-check paths) the main-folder link target's contents are fully intact and the target is a real directory, not a symlink - junction unlinked before worktree removal
- V-04: [functional] suite passes at 510c07b6e969049e58cb7c639971a2263f2b3b98; record pass/fail counts and identify ambient flakes

## Result

<!-- Result lines: keep `evidence:` last on a line, only claimed paths after it;
     every claimed path must sit inside `.agentsflower/tasks/.runtime/T-453.evidence/`
     and be named `T-453.*`. Never put bare `N/N` tokens on an `evidence:` line. -->
Outcome: completed
Verdict: pass
Method: disposable detached checkout of 510c07b6e969049e58cb7c639971a2263f2b3b98 (HEAD verified, tree clean);
my own driver built three disposable fixture repos in the OS temp dir following the new_repo/install_tools/
start_attempt/dev_result recipe from test_gate.py but driving the real `gate.py` CLI end to end - none of the
developer's test methods were re-run. Each fixture: gitignored `dep/assets` existing only in the main folder
(node_modules shape: marker.txt, .bin/tool.cmd, pkg/index.js), a task declaring `- link: dep/assets`, the
launcher-created junction inside the dev worktree, and sha256 manifests of the target taken before/after.
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_gate.py"` -> pass (10 passed / 0 failed, 6.9s, in the 510c07b checkout)
Criteria:
- V-01: pass - `gate.py done T-001` on the link fixture exited 0; the verify record shows the marker check `dep/assets/marker.txt` exit 0 in the worktree run AND exit 0 on the integrated trial-merge run, which is only possible through a materialized junction inside the detached tree. evidence: .agentsflower/tasks/.runtime/T-453.evidence/T-453.fixed-pass.done.log .agentsflower/tasks/.runtime/T-453.evidence/T-453.fixed-pass.T-001.verify.json .agentsflower/tasks/.runtime/T-453.evidence/T-453.fixed-pass.summary.json
- V-02: pass - identical fixture driven by the parent gate (510c07b^ = 7a7b8de, gate.py swapped into an otherwise identical install) exits 1 with `check failed on the integrated result (exit 1)`; the same command shows exit 0 in the worktree run vs exit 1 on the integrated run - the exact field-report signature (Checks pass in the worktree, fail on the integrated result); diff of the two gate versions is saved. evidence: .agentsflower/tasks/.runtime/T-453.evidence/T-453.prefix-fail.done.log .agentsflower/tasks/.runtime/T-453.evidence/T-453.prefix-fail.T-001.verify.json .agentsflower/tasks/.runtime/T-453.evidence/T-453.gate-diff.txt
- V-03: pass - after every run (passing path, pre-fix failing path, fixed failing path) the sha256 manifest of `dep/assets` is byte-identical before/after and the target remains a real directory (no reparse point); on the fixed failing path an inverted probe check (exit 1 only where the marker is visible) is classified `pre-existing failure (the current base fails it too)` - only possible if base_failing materialized the junction on the base tree - and all three files survive, so the finally unlinked it before worktree removal (no follow-through deletion). evidence: .agentsflower/tasks/.runtime/T-453.evidence/T-453.fixed-fail.done.log .agentsflower/tasks/.runtime/T-453.evidence/T-453.fixed-fail.T-001.verify.json .agentsflower/tasks/.runtime/T-453.evidence/T-453.fixed-fail.summary.json .agentsflower/tasks/.runtime/T-453.evidence/T-453.prefix-fail.summary.json .agentsflower/tasks/.runtime/T-453.evidence/T-453.fixed-pass.summary.json
- V-04: pass - suite in the detached checkout of 510c07b6e969049e58cb7c639971a2263f2b3b98: 10 tests ran, 0 failures; the documented ambient flake (test_dashboard TZ fixture, known-issues 2026-12-05) lives outside this scoped suite and did not occur; no flakes observed. evidence: .agentsflower/tasks/.runtime/T-453.evidence/T-453.unittest.log
New defects (outside the task):
- none observed; the developer's own out-of-scope note stands - `Setup - copy:` entries remain unmaterialized in detached trial trees (setup_links filters kind=="link" only), same gap class, outside the V-criteria.
Cannot verify, needs:
- nothing; all checks ran on this Windows box with real mklink /J junctions in temp fixtures.
Proposed memory updates:
- none; the T-446 Result already drafts the CHANGELOG/VERSION/decisions migration wording for the T-376 sweep.

