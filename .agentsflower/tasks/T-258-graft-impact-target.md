# T-258: Graft impact target (F12a)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: none
Independent check: tester
Branch: t-258-graft-impact-target
Worktree: E:/Projects/AgentFlow/worktrees/t-258-graft-impact-target
Resume: none

## Goal

`graft_impact(repo_path, target)` silently drops the target when it looks
like a path: `is_path` selects `["blast", "--format", "json"]` WITHOUT any
file or diff argument, so two different file targets produce the same
repo-wide blast output and the result is not about the named file. Pass the
actual target to the blast call (the graft CLI's documented file/diff
blast form), keep the symbol path (`callers <symbol>`) unchanged, and make
the returned result demonstrably about the requested target. Check how the
graft CLI expects file blast arguments (run `graft blast --help` or read
its docs under `.agentsflower/docs/graft-integration-spec.md`) - do not
guess the flag shape.

## Read first

- `.agentsflower/tools/graft.py` (`graft_impact`, `run_graft_cmd`)
- `.agentsflower/docs/graft-integration-spec.md`
- `.agentsflower/tests/test_graft.py` if present, else graft test coverage
  locations

## Allowed files

- `.agentsflower/tools/graft.py`
- `.agentsflower/tests/test_graft.py`

## Do not touch

- `gate.py` (`graft_blast_radius` wiring is T-259), `studio.py` (status is
  T-260), other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] R-01: `graft_impact` with two DIFFERENT file targets issues two
  distinct graft calls, each carrying its own target - verifiable from the
  invoked argv, not just the output shape.
- [ ] R-02: The returned `data`/`raw` corresponds to the requested file
  (target-scoped blast, not repo-wide); a symbol target still uses
  `callers <symbol>` unchanged.
- [ ] R-03: Error path intact: nonexistent target, graft CLI error, and
  missing graft produce the same classified failure shape as before.
- [ ] R-04: Regression coverage executes nonzero cases asserting the
  per-target argv and per-target result.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_graft.py"`
- `python -m unittest discover -s .agentsflower/tests`
- `git diff --check`

## Result
Outcome: completed
Change: 6f6b805 on t-258-graft-impact-target
Files:
- .agentsflower/tools/graft.py - graft_impact drops the is_path/blast branch; every target issues callers <target> --depth all --json (graft blast is diff-only: its [dir] argument is a repository root, not a file; callers resolves filename-looking queries to file nodes)
- .agentsflower/tests/test_graft.py - test_graft_impact_symbol now asserts the callers argv; new tests test_graft_impact_file_target_carries_target_in_argv, test_graft_impact_distinct_file_targets_distinct_calls, test_graft_impact_error_shape
Checks:
- `python -m unittest discover -s .agentsflower/tests -p "test_graft.py"` -> pass (13 passed / 0 failed)
- `python -m unittest discover -s .agentsflower/tests` -> fail (703 ran: 696 passed / 1 failed / 6 skipped); the failure is test_install.test_git_init_dry_run_creates_nothing, a pre-existing environment defect (see Found, not fixed), unrelated to this diff and reproduced on the unmodified base
- `git diff --check` -> pass
Criteria:
- R-01: pass - two file targets issue two distinct graft calls each carrying its own target, asserted from mock run_graft_cmd argv: ["callers","src/a.py","--depth","all","--json"] and ["callers","src/b.py","--depth","all","--json"] in test_graft_impact_distinct_file_targets_distinct_calls
- R-02: pass - verified end to end with real graft 0.25.0 on a fixture repo: graft_impact(repo, "src/a.py") returned hits [src/b.py#beta, src/c.py#gamma] and "src/b.py" returned [src/c.py#gamma] - target-scoped, not repo-wide; a symbol target still uses callers <symbol> unchanged (test_graft_impact_symbol asserts argv)
- R-03: pass - test_graft_impact_error_shape asserts the unchanged failure shape {ok: False, exit_code: 1, data: None, raw: <cli error>, target: <target>} for a nonexistent target; graft-CLI errors and missing graft still flow through the unchanged run_graft_cmd path ({ok: False, raw: "[graft error] ..."})
- R-04: pass - three nonzero regression tests execute asserting per-target argv and per-target result (test_graft_impact_file_target_carries_target_in_argv, test_graft_impact_distinct_file_targets_distinct_calls, test_graft_impact_error_shape); both file-argv tests failed before the fix with [blast, --format, json]
Found, not fixed:
- test_install.test_git_init_dry_run_creates_nothing fails deterministically on this host, pre-existing: the user profile C:\Users\Win10Pro is itself a git work tree, so %TEMP% fixture dirs resolve a git toplevel and rev-parse --verify HEAD succeeds inside the dry-run target; install.py then skips the "git commit" plan action the test expects. Reproduced on the unmodified base via stash; install.py and test_install.py are outside Allowed files.
- .agentsflower/docs/graft.md documents `agentsflower graft impact <file-path>` as "git diff blast radius" and .agentsflower/docs/graft-integration-spec.md maps impact <path> to `blast --format json`; both are now stale (file targets use the callers file-node blast) - doc updates outside Allowed files.
Proposed memory updates:
- known-issues: on this host %TEMP% fixtures sit inside the C:\Users\Win10Pro git work tree, so git-dependent temp-dir tests can see a spurious toplevel/HEAD (test_install.test_git_init_dry_run_creates_nothing fails deterministically); a fixture root outside the profile repo or a git-env scrub in sh() would fix the class.
- graft-integration-spec addendum: graft 0.25.0 `blast` is diff-only ([dir] = repository root, --base ref); there is no file-target blast argument - file-scoped impact is `callers <file> --depth all`, which resolves kind:"file" nodes by path.
