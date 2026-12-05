# T-275: Verify the landed SHA (F21a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-275-review-landed-sha
Worktree: E:/Projects/AgentFlow/worktrees/t-275-review-landed-sha
Resume: 9751465ec3763a29af035ec148b5986bc605ae9b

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
- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err); ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad) <= {'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing'}); sys.exit(0 if ok else 1)"`  # full suite; tolerates only the two documented pre-existing defects
- `git diff --check`

## Result
Outcome: completed
Change: 9751465ec3763a29af035ec148b5986bc605ae9b on t-275-review-landed-sha
Files:
- .agentsflower/tools/gate.py - new `referenced_artifact` (tester -> Verifies commits with Verdict pass only; developer -> Result Change) and `none_ref_problems`: in the `none` branch of evaluate(), every `T-NNN` token in the reason must name a done task with a resolvable verified artifact; per repository each path the carrier changed (`main...<branch>`) must sit inside a referenced artifact's own `main...<sha>` change set and be content-identical to a covering reference (`<sha>..<branch>` name-only diff); violations fail verify naming the needed fresh check. `changed_by` now keeps the per-repo changed-path lists; `accept.py` untouched (it calls `gate.py verify`, so the flag surfaces there too).
- .agentsflower/tests/test_done_gate.py - new `CarrierRefTests` (6 tests): equivalent carrier pass, divergent-resolution fail, outside-the-verified-set fail, reference-not-done fail, plain-reason pass, and the developer-Change-reference variant.
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_done_gate.py"` -> pass (32 ran / 0 failed)
- `python -m unittest discover -s .agentsflower/tests -p "test_accept.py"` -> pass (10 ran / 0 failed)
- `python -c "import re,subprocess,sys; ..."` -> pass (exit 0; raw discover 706 ran / 1 failed) - sole failure `test_install.InstallTests.test_git_init_dry_run_creates_nothing`, a pre-existing environmental defect unrelated to this diff: on this host `%TEMP%` sits inside the `C:/Users/Win10Pro` git work tree, so install.py's dry-run probe `git rev-parse --verify HEAD` under the temp target sees the enclosing repo's HEAD and the plan correctly omits 'git commit'; install.py and test_install.py are byte-identical to the base (verified `git diff 263ae19..HEAD` empty). Reproduces in isolation.
- `git diff --check` -> pass (clean, also `git diff --check 263ae19..HEAD`)
Criteria:
- V-01: pass - `test_equivalent_carrier_passes`: a carrier merging the T-002-verified SHA unchanged passes `gate.py verify` (exit 0); every changed path is inside the referenced change set and content-identical.
- V-02: pass - `test_divergent_resolution_fails` and `test_content_outside_the_verified_set_fails`: a carrier whose resolution content differs from the verified artifact, or that changes a path outside the referenced change set, fails verify with 'merge resolution differs from the verified artifact ... needs a fresh independent check (Independent check: tester)' / 'changed file outside the verified change set ... needs a fresh independent check (Independent check: tester)'.
- V-03: pass - `test_plain_reason_keeps_the_old_rule`: `none - <plain reason>` with no `T-NNN` token adds no check - a mutated carrier still verifies as before (plus every pre-existing `none - <reason>` test in this file stays green).
- V-04: pass - `test_reference_not_done_fails`: `none - T-002` with the referenced task 'ready' in the ledger fails verify with 'Independent check 'none' cites T-002, which is 'ready', not done'.
- V-05: pass - evidence: .agentsflower/tests/test_done_gate.py - `CarrierRefTests` runs 6 nonzero cases covering V-01..V-04 (fixture: real disposable git repo, done tester reference via `Verifies`, done developer reference via `Change`, merge carrier with optional mutation).
Found, not fixed:
- `test_git_init_dry_run_creates_nothing` (test_install.py) is environment-fragile: it assumes the temp dir is outside any git work tree; with a git repository at `C:/Users/Win10Pro` every `%TEMP%` child is inside one. The underlying product defect: `install()`'s dry-run `--git-init` path probes real git state (line ~512 `rev-parse --verify HEAD`), so under an enclosing repo it misreads the ancestor HEAD; the plan should treat a would-be-`git init` target as having no HEAD. Outside Allowed files; needs a scoped task.
- `.agentsflower/tools/tick.py` (~line 485) suggests 'accept' for any developer with `Independent check: none*` without evaluating a `T-NNN` reference; advisory only - the real gate (`gate.py verify` via accept.py) now refuses non-equivalent carriers. Outside Allowed files.
- Multi-reference semantics: a `none` reason naming several tasks (e.g. 'verified by T-083/T-085/...') requires every named task done and each changed path covered by and identical to at least one of their artifacts - the strict generalization of the pinned single-reference rule.
Proposed memory updates:
- none (worker role writes no Canonical Memory)
