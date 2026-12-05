# T-240: Recoverable install on write error (F04b)

Role: developer
Tool: devin
Model: swe-2-high, effort=high
Stage: 10
Depends on: T-239
Independent check: tester
Branch: t-240-recoverable-install-write-error
Worktree: E:/Projects/AgentFlow/worktrees/t-240-recoverable-install-write-error
Resume: none

## Goal

A filesystem write error during install must leave a recoverable
state: re-running install after the error completes without
requiring the user to delete files, and partial artifacts from the
failed run cannot corrupt the retry.

Concrete shape (pinned after T-239 landed): `Plan.write`/`Plan.copy`
already record each written path on `plan.written` and re-runs are
mostly idempotent (`filecmp` skip for copies, exists-check for stubs).
The defect is that an OSError partway through the file loop leaves
half-written installer state whose leftovers can break the retry
(truncated file, half-copied template dir, a written file that
blocks a later `exists()`/`filecmp` decision). This task makes the
failed install self-cleaning: on a write/copy error, either remove
or roll back the entries on `plan.written` (installer-owned only -
never pre-existing user files) before propagating, OR prove the
existing partial state is already fully retry-safe for every
injected point; in either case a plain re-run must complete. The
tests inject the error at nonzero points in the copy loop (e.g. a
read-only dst or a patched Plan.copy) and assert the re-run
completes with a correct final tree.

## Read first

- `.agentsflower/tools/install.py` (write/copy sequence, idempotency)
- `.agentsflower/tests/test_install.py`

## Allowed files

- `.agentsflower/tools/install.py`
- `.agentsflower/tests/test_install.py`

## Do not touch

- Other tools, state files, remotes, pushes, deployment.

## Acceptance criteria

- [ ] R-01: Injected write error mid-install, then plain re-run: install completes cleanly.
- [ ] R-02: Retry needs no manual deletion of installer-owned files.
- [ ] R-03: User-owned pre-existing files are never deleted or clobbered on retry.
- [ ] R-04: Regression coverage executes nonzero error-and-retry cases.

## Checks

- `python -c "import re,subprocess,sys;r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True);err=r.stderr or '';bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err);ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad)<={'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing'});sys.exit(0 if ok else 1)"` (tolerates ONLY the two named known-bad tests; any other failure or >2 fails the check)
- `git diff --check`

## Result
Outcome: completed
Change: d8b12a3082be1db5bafd184a196425dc8ddd90b8 on t-240-recoverable-install-write-error
Files:
- .agentsflower/tools/install.py - Plan records rollback data (pre-write bytes per written path, installer-created dirs) and gains rollback(); the write phase of install() runs inside try/except BaseException -> rollback -> re-raise; project registration moved after the last write so a rolled-back run leaves no phantom registry entry
- .agentsflower/tests/test_install.py - two error-and-retry tests: Plan.copy raises at the 5th copy; Plan.write raises on CLAUDE.md after AGENTS.md was already merged
Checks:
- `python -c "import re,subprocess,sys;r=subprocess.run([sys.executable,'-m','unittest','discover','-s','.agentsflower/tests'],capture_output=True,text=True);err=r.stderr or '';bad=re.findall(r'(?:FAIL|ERROR): (\w+)',err);ok=r.returncode==0 or (bad and len(bad)<=2 and set(bad)<={'test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease','test_git_init_dry_run_creates_nothing'});sys.exit(0 if ok else 1)"` -> pass (810 ran / 0 failed, 6 skipped)
- `git diff --check` -> pass
Criteria:
- R-01: pass - OSError injected at the 5th owned-file copy left a partial tree before this fix; now the failure rolls back (.agentsflower absent, git status clean) and the plain re-run installs a correct tree. evidence: .agentsflower/tests/test_install.py
- R-02: pass - rollback removes files the run created and restores files it overwrote; the retry needs no manual deletion and no --update. evidence: .agentsflower/tools/install.py
- R-03: pass - pre-existing user files are never deleted: prior bytes are recorded per path and restored (AGENTS.md asserted byte-equal to the committed user content); only files the run created are removed. evidence: .agentsflower/tests/test_install.py
- R-04: pass - two nonzero injection points execute: mid copy-loop (Plan.copy call 5 of the owned-file loop) and late write phase (Plan.write on CLAUDE.md). evidence: .agentsflower/tests/test_install.py
Found, not fixed:
- none observed
Proposed memory updates:
- install.py is self-cleaning on write failure: Plan.write/Plan.copy record prior content and created dirs, and install() rolls back on any failure in the write phase - a plain re-run starts from the pre-install state; future install tests can inject Plan.write/Plan.copy failures and assert plain retry.
