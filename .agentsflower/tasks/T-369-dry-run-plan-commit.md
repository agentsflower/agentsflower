# T-369: Dry-run git-init plan includes the commit action (F05c)

Role: developer
Tool: devin
Model: swe-2-high
Backup Tool: agy
Backup Model: gemini-3.8-flash-high
Stage: 10
Depends on: T-241
Independent check: tester
Branch: t-369-dry-run-plan-commit
Worktree: E:/Projects/AgentFlow/worktrees/t-369-dry-run-plan-commit
Resume: none

## Goal

`test_install.InstallTests.test_git_init_dry_run_creates_nothing`
fails deterministically on this host (verified at pristine base
`787f042` by T-261): the dry-run `install(..., git_init=True)` plan
omits the `git commit` action although the real install performs
the initial commit. The dry-run plan must mirror the real
sequence of filesystem/git actions without executing them - a
plan that drops `git commit` misreports what install will do.

Fix `.agentsflower/tools/install.py` so the dry-run plan records
the same `git commit` action the real git-init path performs
(plus any other real-install actions the plan currently drops -
audit the dry-run plan against the real path and align them; the
test asserts the commit action is present and nothing is
executed).

This is template-owned: follow the project rule - CHANGELOG.md
entry, `.agentsflower/VERSION` bump, dated
`.agentsflower/state/decisions.md` entry, migration note saying
what an installed project must do (regenerate or accept the plan
change).

## Read first

- `.agentsflower/tools/install.py` - the `install()` dry-run plan
  assembly and the real git-init path (`git init` / add / commit)
- `.agentsflower/tests/test_install.py` -
  `test_git_init_dry_run_creates_nothing` and neighboring dry-run
  assertions
- `.agentsflower/docs/project-rules.md` - template-owned release
  bookkeeping rules

## Allowed files

- `.agentsflower/tools/install.py`
- `.agentsflower/tests/test_install.py`
- `CHANGELOG.md`
- `.agentsflower/VERSION`
- `.agentsflower/state/decisions.md`

## Do not touch

- Other tools, install/entry-point sync behavior beyond the plan
  fix, state files besides decisions.md, remotes, pushes.

## Acceptance criteria

- [ ] G-01: `test_git_init_dry_run_creates_nothing` passes on this
  host.
- [ ] G-02: The dry-run plan enumerates every real git-init action
  (init, add, commit) in order and still executes nothing -
  proven by the test and by plan-vs-real comparison in the code.
- [ ] G-03: No other dry-run or real install behavior regresses;
  the rest of `test_install.py` stays green.
- [ ] G-04: CHANGELOG entry + VERSION bump + dated decisions.md
  entry with migration note.

## Checks

- `python -m unittest discover -s .agentsflower/tests -p "test_install.py"`
- `python -c "import re,subprocess,sys; r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True); err=r.stderr or ''; bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err); ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad) <= {'test_watchdog_enforces_the_persisted_deadline','test_git_init_dry_run_creates_nothing'}); sys.exit(0 if ok else 1)"`  # full suite; tolerates only the documented pre-existing defects
- `git diff --check`

## Result
