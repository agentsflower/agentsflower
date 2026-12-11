# Known Issues

- 2026-12-11 - T-483 verify #1 reproduced the Windows acceptance-flake wall in two exact forms: `test_scenario_bug_fix_simulated_worker` hit PermissionError reading a temp `.runtime/T-001.json`, and `test_tick_launch_uses_launcher_transition_without_model` observed the fake worker still `running`. Both isolated reruns passed on the unchanged exact artifact, verify #2 then passed the full suite, and integrated acceptance passed. Treat this as the documented temp-file/process-timing environment class, not product evidence; preserve `.agentsflower/tasks/.runtime/T-483.accept-flake-isolated-rerun.txt` as the diagnostic breadcrumb.
- 2026-12-11 - T-282 acceptance reruns confirmed the 2026-12-09 Windows acceptance-flake wall in two more forms: an integrated trial tree under a temp root can leave `test_chat_subprocess_timeout_terminates_process` waiting on HTTP while the Studio server thread scans temp siblings in `find_projects`, and studio full-suite runs can fail with WinError 10053 plus a temp-fixture race (`race_pool_proj/.agentsflower/state/tasks.md` missing). The same artifact/full-suite input had already passed verify twice; isolated/scoped reruns passed. Treat these as fixture/environment defects, not new product evidence; a fixture-hardening task remains the proper repair.

- 2026-12-11 - pre-merge tester recovery trap after early developer acceptance: the mechanical flow can accept a developer when one exact-SHA tester is done even while another planned tester is still open; cleanup then removes the developer branch/worktree, so relaunching the remaining pre-merge tester fails preflight (`branch ... is at None`) and its review-isolation baseline cannot be reproduced. Observed on T-266/T-472. Recovery used here: restore the exact verified SHA as the original branch plus a clean worktree only for the recovery launch, then remove those temporary refs after the tester is accepted. A future machinery/policy repair should model required tester pairs or a post-merge tester mode; do not weaken exact-SHA evidence to work around it.

- 2026-11-14 - `/api/task/create` (studio.py) still emits non-backticked
  `## Checks` bullets while `register_task_pool` emits the parseable form
  (T-235); the endpoint is synthesis-gated today but a task written through
  it would now fail verify under the zero-executable rule. Follow-up:
  unify the emission or deprecate the endpoint. Also `_template.md`'s
  "a check without a command ... give the task a Tester" hint predates the
  C-03 refusal - a developer task with all-manual Checks now refuses
  verify even with a done tester; the hint needs the consequence noted.
- 2026-11-14 - `test_wall_clock_timeout_kills_the_tree_and_records_an_error`
  is a load-dependent timing flake (T-297 class): wait_state can observe
  the error record before machine_capacity.release runs, so the registry
  assertion races; passes in isolation. Added to the tolerated-failure set
  in T-274's check until a dedicated repair lands.

- 2026-11-14 - An interrupted `.agentflow` -> `.agentsflower` migration left a
  docs-less remnant that made the `--update` re-run refuse on "uncommitted
  changes" and orphan real state/tasks. Fixed by T-339 (resume detection +
  canonical-side check); verified by T-395 with byte-for-byte convergence
  repro. Remaining migration-interruption surfaces (steps 3-4:
  `_merge_protected` parked losers, rmdir/leftover rename) are owned by
  T-341/T-342. All three surfaces now merged: T-339 (resume detection),
  T-341 (`_merge_protected` parked losers), T-342 (rmdir/leftover rename).
  Plain non-update install still ignores a docs-less remnant -
  pre-existing, needs an Orchestrator decision (refuse vs merge).

- 2026-11-14 - `invalidateTreeCache` (.agentsflower/studio/studio.js) was
  defined-but-uncalled after T-262 removed the five retired DOM bindings: its
  only call site sat inside the removed `if (btnChatRefresh)` block, and
  btnChatRefresh always resolved null, so it was already unreachable. Removed
  by T-280's dead-code sweep (flagged by T-393 and T-394). Closed.

- 2026-10-17 - Codex CLI Windows sandbox denies every write outside the task
  checkout: T-029 attempt 1 on codex completed a real review of 2c58157
  (verdict fail, per-criterion evidence in .runtime/T-029.1.log) but could not
  write the Result file despite the launcher's --add-dir tasks grant, and
  unittest runs were environment-blocked because Python could not create temp
  dirs (sandbox backend windows_sandbox permission_denied). Codex is therefore
  unusable for AgentFlow worker tasks on this Windows machine until that
  sandbox write path works; testers fall back to devin per Recovery.
- 2026-10-17 - Remote CI run 39026298541 (main@50adf65) FAILED: all three
  windows-latest and all three macos-latest test jobs exit 1 at
  `python -m unittest discover`; all three ubuntu-latest jobs and both
  package-integration jobs pass; mcp job skipped by dependency. Local Windows
  10 / Python 3.13 reproduces green (204 tests) even with the CI env
  (AGENTFLOW_MACHINE_STATE_DIR, PYTHONUTF8), so the failure is specific to the
  windows-2025/macos-arm64 runner environments. Job logs are not publicly
  readable (API 403) - exact failing tests need authenticated log access or a
  rerun. Candidates: the never-verified Darwin ps/killpg fallback, the Windows
  registry os.replace flake, junction/symlink privilege assumptions. No macOS
  pass is claimed anywhere.
- 2026-10-17 - T-022/T-023 independently verified bounded registry replacement
  retry and removal of conductor plaintext env handover at 0420265 (main 2.11.11).
  Earlier registry/conductor entries are mitigated by this accepted fix; reopen
  registry reliability on observed retry exhaustion. Real handover tested on
  pwsh 7; Windows PowerShell 5.1 compatibility is static evidence only.
- 2026-10-17 - Built-in CLI probes originally missed Devin workspace-trust and
  Codex non-Git flags. Fixed/independently verified in accepted T-024/T-025. Real
  Devin probe passed; no probe bypass/custom command was used as model proof.

- 2026-10-16 - Registry os.replace WinError 5 is recurring, not just one observed
  incident: final main (2.11.8) checkpoint suite ran 124 tests with one error in
  test_tick.test_disabled_subscription_access_temporarily_skips_the_tool; stack
  ends in machine_capacity._locked replacing a disposable registry JSON. T-017's
  candidate 151-test run passed. T-021 independently reproduced it twice in two
  full-suite runs on the bafc2a0 checkout (one error each: test_tick, then
  test_dispatch; both green standalone) - likely a scanner/AV briefly locking
  registry.json; a retry-with-backoff on os.replace would harden it, and it may
  also explain T-020's one-off test_route exit-1-vs-4 flake (same subprocess
  registry path). Scope a bounded Windows registry reliability investigation
  separately; do not hide this behind an eventual rerun pass.

- 2026-10-16 - T-014 worker env-file/custom model-probe defects were independently
  verified fixed in candidate 1e0bd87 by T-017 (151 Windows tests). This resolves
  the earlier probe-gap entry for that candidate only; main is still 2.11.8.
- 2026-10-16 - conductor.ps1 Start-Orchestrator still writes AGENTFLOW_* raw into
  conductor.env.json. Pre-existing Windows-only path, outside launcher repair
  ownership. Review a separate bounded secret-handover repair before public launch.
- 2026-10-16 - Old main limitHit regex misreads successful reports discussing
  quota tests as exhaustion. Candidate 1e0bd87 requires nonzero exit and includes
  a regression. Do not treat the flag alone as provider evidence; inspect exit/log.
- 2026-10-16 - test_route fixture environment/registry leakage is independently
  verified fixed in 1e0bd87; a transient Windows registry os.replace Access denied
  occurred once during developer runs but not T-017's independent full run.

- 2026-10-16 - Resolved at bafc2a0 (merged eb59c7c): T-019's real Linux run
  (Docker python:3.12-slim, WSL2 kernel) had found two product defects
  (run_logged spawned the tool without start_new_session, so killpg self-killed
  the worker on timeout; accept.py `merge-tree --write-tree --quiet` unsupported
  by Debian git 2.47.3) plus one env-dependent fixture (test_endcheck merge
  without git identity). T-020 repaired all three and T-021 independently
  re-verified 151 tests green on the real Linux kernel (git 2.47.3). macOS
  (Darwin ps-based pid_start/tree_pgroups fallback) remains fully unverified;
  Linux pass never implies macOS.
- 2026-10-16 - Candidate resource probes establish account/catalog access, not
  entitlement to the selected model. T-014 closes this and raw probe argv secret
  persistence; do not accept the stronger AC-06 guarantee on existing evidence.
- 2026-10-16 - Main baseline had one transient WinError 5 replacing a disposable
  registry during test_dispatch; narrow rerun passed 5/5. Candidate independently
  passed full suite 147/147 verbatim. Investigate if reproducible.

Errors, dead ends, and constraints of the AgentFlow template. Each entry: date, issue, when to look again.

- 2026-10-03 - Claude as Tester cannot be sandboxed on Windows: review isolation is detected after the attempt (attempt `error`), not prevented. Reopen if Claude Code gets a Bash sandbox on Windows.
- 2026-10-03 - `limitHit` is a text match ("usage limit", "rate limit", "quota") on the last 50 log lines; a task whose output mentions these words can be misread. Reopen if a tool reports limits in a structured way.
- 2026-10-03 - Runtime state is not committed: on a fresh clone `ledger.py set --status done` needs `gate.py verify` to run again.
- 2026-10-03 - `## Checks` commands run in PowerShell on Windows and `sh` elsewhere; a command written for another shell fails verify.
- 2026-10-03 - Antigravity IDE cannot be automated: its attempts are `-Manual` and end with `-MarkFinished`. CLI note (2026-10-21): the `agy` CLI is automated - developer and tester run non-interactive `-p --output-format stream-json`; only the IDE stays `-Manual`.

- 2026-10-18 - Resolved at fc2c37c (T-082, independently verified by T-083): backup_ok
  did not consult quota-group holds - an adequate backup held after assessment was
  admitted by the artifact API (T-075 P3 probe). backup_ok now consults
  machine_capacity.limit_until for the backup tool+quota_group at call time.
- 2026-10-18 - test_plan_route.py still reads the real machine registry through
  eligibility->limit_until (T-075 V-06 disclosure; T-083 confirmed it a real
  test-isolation defect: a disposable codex hold reproduces an assertion failure
  and a NoDecision error). Passes today against agy holds; fix in a separate
  scoped task - recheck when a codex/devin hold exists.
- 2026-10-18 - ledger.py _write_atomic can hit transient WinError 5 on os.replace
  (seen once in test_approval during the T-082 full suite; isolated rerun 5/5,
  T-083 did not reproduce). machine_capacity._replace_retry guards the same
  pattern elsewhere; a bounded hardening task may apply it to ledger writes.
- 2026-10-18 - REPEATED authoring defect (T-052->T-056, now T-082->T-084): a
  successor contract that inherits an unmerged base must declare the whole
  git diff main...HEAD file set in Allowed files, not only the delta commit -
  scope verification diffs the branch. Orchestrator checklist item until the
  rule lives in a template or gate.
- 2026-10-18 - test_routing_scheduler.py wrote its "live" holds at the fixed
  module constant AT (2026-10-18T12:00Z) + 1h; after 13:00Z the hold is
  permanently expired and test_a_held_backup_group_stays_scoped_and_refused
  fails deterministically (T-092 V-03). Lesson: "future" test data must derive
  from the run time, never a fixed wall-clock constant. Repair: T-094
  (T-093 consumed its duration budget on stopped attempts; its attempt 2
  committed the fix as 0b82f61, preserved on branch
  t-093-fixed-clock-test-repair for T-094 to carry).
- 2026-10-21 - gate.py endcheck crashes when the task worktree is already
  deleted at attempt end: worktree_copy_problems() -> commits.splitlines() on
  None (observed stopping T-093 attempt 2 after its worktree folder was
  removed first). The attempt still records stopped/error, but the crash hides
  the real endcheck outcome. Fix: tolerate a missing worktree in endcheck;
  recheck on the next stale-worktree stop.
- 2026-10-18 - devin CLI authentication is restored (`devin auth status`:
  logged in, Vladimir Chernetsov); the 21:27 launch block is resolved and
  managed devin launches are usable again.
- 2026-10-21 - RESOLVED (rotation commit, 2026-10-21): gate.py `paths()` now
  splits comma-separated bullets and strips trailing punctuation. Formerly it
  parsed only the FIRST whitespace token of each `Allowed files` bullet, so
  comma-separated path lists silently failed (a trailing comma broke the first
  path and the rest never registered) and `verify` flagged genuinely-allowed
  inherited files as out of scope (cost T-094 an otherwise green artifact).
  One path per bullet remains the authored convention.
- 2026-10-21 - install.py:269's 2.1-layout refusal tells readers to see
  GUIDE.md "Migration from the root layout", but the guide's section is
  "C. Migrate the old layout" (found by T-102, pre-existing in both files).
- 2026-10-21 - Quoting an `evidence:` marker inside Result prose makes the
  evidence-path validator count the following tokens as claims (T-100 V-03
  flagged '/' and 'roles/_template/protocol' from a quoted example; fixed by
  rewording). Authoring rule for workers: the literal `evidence:` may appear
  once per line, before the real claim paths only.
- 2026-10-24 - Evidence files under `.agentsflower/tasks/.runtime/` must have a
  basename starting `T-NNN.` (the task's own id), not just live inside a
  `T-NNN.evidence/` folder (gate.py `evidence_problems` checks the basename).
  Cost T-131 a verify refusal on otherwise complete work (`check1_test_studio.txt`
  -> renamed `T-131.check1_test_studio.txt`). Task Files already instruct
  workers via AGENTFLOW_EVIDENCE; the devin worker missed the prefix rule.
- 2026-10-24 - `gate.py stage 7` FAIL: ledger rows T-121, T-123, T-124,
  T-126, T-127, T-128, T-129 are `done` but their Task Files do not exist in
  `.agentsflower/tasks/` (never committed - no trace in git history or
  worktrees). Stage 7 cannot close until the human decides how to reconcile.
- 2026-10-24 - test_run_task.py on Windows: an orphaned fixture child
  (notepad.exe, PID seen 38452) can outlive its test under a full-suite run,
  failing a later launch test ("process still running" refusal) and a runtime
  temp-file read (PermissionError). Both tests pass in isolated rerun; T-132
  hit this, unrelated to its change. Candidate fix: harden fixture teardown
  or serialize those tests.
- 2026-10-24 - Ledger round-trip loses Notes containing a literal `|`:
  the launcher's `ready` -> `in progress` rewrite re-parses the row by
  splitting on `|`, so T-134's note "resizers (|| grip), ..." was truncated
  to "resizers (". The documented sanitizer (`|` -> `/`) only guards values
  written through ledger.py, not rows already carrying a raw `|`. Note
  restored via `ledger.py set --notes` (stored as `// grip`). Authoring
  rule: keep `|` out of ledger Notes; a durable fix is a developer task on
  the ledger row parser/serializer.
- 2026-10-24 - Task-contract upstream ids can name skills or be simply wrong:
  T-139's `emilkowalski/design-eng@main` resolves to skill `emil-design-eng`
  inside `emilkowalski/skills`; T-140's `michaell/chrome-mv3@main` 404s (worker
  substituted the catalog's designated Domain-4 source, T-146 judged the
  substitution faithful). Authoring rule (endorsed by T-140/T-146): the
  Orchestrator resolves every `metadata.source` id to a real repo+path before
  launch, and ATTRIBUTION "Upstream path" must hold the repo path
  (`skills/taste-skill`), not the upstream skill's `name:` field
  (`design-taste-frontend` - the exact T-142 V-05 defect).
- 2026-10-24 - Carrier-defect class, third instance (after T-082->T-084,
  T-094->T-095): T-144's human-written contract omitted
  `.agentsflower/dashboard/common.css` from `Allowed files` though the contract
  itself required editing it; T-147 verified the artifact pass on 9446803 but
  scope verify could not accept. Remedy: carrier successor T-148 declares the
  full `git diff` file set. Authoring rule stands: `Allowed files` must cover
  every file the contract's own goals require touching.
- 2026-10-25 - Silent ledger row drop: T-166's row vanished from `.agentsflower/state/tasks.md` between ~00:14Z and ~06:20Z while other rows updated fine (file ends T-165 -> T-167). Suspected stale-snapshot `ledger.save`/`_write_atomic` rewrite from a concurrent writer (worker-side register_task_pool/move_task_stage paths touch tasks.md). Row restored by hand. Watch for recurrence.
- 2026-10-25 - Tester Result gate failures repeat: evidence lines with `evidence:` followed by prose/bare basenames, or `.runtime/<task>.evidence/` files without the `T-NNN.` filename prefix, fail verify as out-of-scope path claims (T-154, T-156 this session; earlier T-141/T-147/T-075/T-080). Mitigation in place: pending tester Task Files carry an explicit evidence-format hint line; fixes so far were a re-attempt (T-154) and surgical renames/rewording with verdicts unchanged (T-156).
- 2026-10-25 - test_scenarios.test_scenario_interrupted_merge_resume_simulated
  is flaky on Windows (PermissionError reading its temp tasks\.runtime\T-001.json
  while a simulated attempt file is still held); passes on isolated and
  full-suite rerun. Observed by T-173's worker and T-174's tester on the same
  day; same Windows temp-fixture flake class as the documented test_run_task.py
  entry. Reopen as a task if it starts failing deterministically.
- 2026-10-25 - Pre-existing Studio limitation (flagged by T-174's tester,
  unchanged by T-173): the sidebar is fixed 200-450px and never collapses;
  at <=~600px viewports the workspace pane is narrower than the 320px card
  minimum, so capacity cards are clipped with no horizontal scroll.
  Card-internal layout stays collision-free; candidate for a future
  responsive-layout task.
- 2026-10-25 - test_studio suite couples to ambient repo state: `.agentsflower/state/project-models.json`
  (written by Studio platform toggles) is read by `probe_capacity` during tests run in the main folder.
  With platforms marked `enabled: false` locally, 5 capacity/probe tests fail
  (test_probe_marks_missing_platforms, test_probe_scans_platforms_and_serves_cache,
  test_probe_single_platform_codex_catalog_fallback, test_probe_single_platform_serves_own_cache,
  test_codex_models_come_from_live_cli); clean checkouts pass. File now gitignored as local state
  (same class as attached_projects.json). Candidate fix: isolate the project-state read in tests.
- 2026-10-26 - T-184's full-suite verification at f06988f hit the Windows temp-fixture
  flake class 4 times across 3 verbatim runs (3x PermissionError WinError 5 on os.replace
  of a %TEMP% tasks.md in ledger._write_atomic tests; 1x fake-codex fixture process left
  'running'). Different test each run, all pass isolated, none in the T-183 diff.
  Frequency on this host is higher than the single prior observations - if it keeps
  rising, schedule the documented remedies (bounded os.replace retry on ledger writes,
  fixture teardown hardening in test_run_task.py).
- 2026-11-13 - Deterministic pre-existing failure
  `test_install.InstallTests.test_git_init_dry_run_creates_nothing`: the dry-run
  `install(..., git_init=True)` plan omits the `git commit` action although the real
  install performs it. Verified at pristine base 787f042 by T-261 attempt 1
  (change stashed) and again on attempt 2's full-suite run (702/1). install.py /
  test_install.py are Stage-10 pool files - repair tracked as T-369 on the
  install.py file group.
- 2026-11-13 - Residual watchdog escape after T-351: a descendant whose
  intermediate parent was never recorded in the pre-kill snapshot and exits
  before the rescan is still unreachable (orphan ppid references a dead,
  never-recorded pid). Reproduced by T-350's mini_repro at the T-351 artifact
  (T-365 review). Repair tracked as T-368 (ancestor-walk rescan); accept-phase
  contracts tolerate the named `test_watchdog_enforces_the_persisted_deadline`
  flake until it lands.
- 2026-11-13 - T-368 (f4964f4) sharpened the residual watchdog boundary: the union
  ppid-map rescan now covers dead never-recorded intermediates that were alive at
  kill_tree entry (missed by the managed snapshot). An intermediate dead BEFORE
  kill_tree entry leaves no recorded linkage anywhere and remains unreachable
  without a working job backstop or lifetime recording - the literal
  T-350 mini_repro still prints ESCAPED at f4964f4. Fixing that last shape needs
  the Windows job backstop (absent on this host) or recording during the worker's
  life.
- 2026-11-14 - The two-name tolerant full-suite check originally shipped with the
  TRUNCATED test name `test_watchdog_enforces_the_persisted_deadline` in its
  exact-match set; the `(\w+)` capture yields the full method name
  `test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease`, so the
  watchdog tolerance was dead code (dry-run tolerance still worked). Corrected in
  all contracts on 2026-11-14; substring-style checks (`in err`, the T-252 form)
  were never affected.
- 2026-11-14 - gate.py `paths()` parses only `-`-bulleted lines: an Allowed files
  (or Do not touch) bullet wrapped onto continuation lines silently drops the
  wrapped paths from scope (T-279 was the live case - graft.md + graft-integration-spec.md
  flagged outside Allowed). Write one full-path bullet per line.
- 2026-11-14 - Concurrent accept drivers stale each other's verify records: a merge
  landing between another accept's verify and its ledger-set invalidates the
  base binding (own-merge exception covers only same-task merges). One driver at
  a time; also watch for stray manual `accept.py` invocations (an unauthorized
  `accept.py T-114` briefly ran 05:06 and self-terminated, no merge).
- 2026-11-14 - T-259 (cbfda4b): graft blast-radius preflight is inert for
  `.agentsflower/` paths - `graft build` cannot index dot-dirs ("dot-dirs are
  never overridable"). The check fires in installed projects whose tasks name
  ordinary source paths; the template's own dogfooding gains nothing from it.
  Graft CLI limitation, not a defect in the wiring. Also: each preflight probe
  costs one `graft callers` subprocess per allowed path per open task - watch
  for latency on warm-graph repos with many open tasks.
- 2026-11-14 - Contract-authoring pitfall: Allowed-files paths must be real repo
  paths - T-270's contract said `.agentsflower/tools/dashboard/snapshot.py` but
  the file lives at `.agentsflower/dashboard/snapshot.py`; the artifact then
  reads as outside scope at verify. Corrected in place.
- 2026-11-14 - T-408's verbatim suite rerun hit `test_dispatch_grant_becomes_worker_lease`
  once (PermissionError on a temp .runtime file in test_launcher_lifecycle.py); passes
  in isolated rerun. Same Windows temp-fixture flake class as the documented
  test_run_task.py/test_scenarios entries; watch frequency before tasking a fix.
- 2026-11-15 - T-274 disclosed: a recorded-running attempt with no pid still
  reports dead at --status but retains its task lock (attempt_held path,
  deliberately not reconciled - a pid-less record can never be confirmed dead).
  Ledger/dashboard consumers read the reconciled record rather than running
  their own liveness checks.
- 2026-11-15 - /api/task/synthesize residuals flagged by T-413/T-414 (verified,
  bounded): (a) the canned empty-body demo discussion (studio.py since T-136)
  still yields studio.py/test_studio.py Allowed paths - now flagged
  scope_uncertain rather than silently asserted; consider emitting empty
  allowed_files for demo tasks. (b) an item with no file token in a
  partially-scoped discussion inherits the whole-discussion blast with
  scope_uncertain=false (the `or blast["affected_files"]` fallback), so pools
  can still carry a confidently wrong Allowed scope.
- 2026-11-15 - T-245 disclosures: studio.js pool/task cards do not render the
  new `assessment` field (UI outside T-245's Allowed files; the API carries it).
  `/api/task/create` still writes a bare `Model:` line without a draft marker
  (legacy guarded path, same class as the checks-emission gap already tracked).
- 2026-11-15 - T-246 disclosures: (a) project_model_fallback.executable() treats
  any non-provider platform key as executable, so an unknown-platform default is
  offered back as its own fallback; resolve_task_worker_model detects the
  identity and reports no-activated-fallback (T-248 owns unifying admission).
  (b) /api/task/create bypasses register_task_pool's normalization (no
  plan.json, no model_warning in the file) - pre-existing shape, only model
  resolution was unified.
- 2026-11-15 - T-247 disclosure: studio.js reload path drops the persisted
  `error` flag when rebuilding thread items, so a persisted refusal replays as a
  normal assistant bubble and can re-enter later prompt bodies. Outside T-247's
  Allowed files; candidate for the studio.js cleanup scope.
- 2026-11-15 - T-247/T-420 finding: chat admission (studio.py execute_chat_query)
  runs AFTER format_chat_prompt, which issues local read-only git subprocesses
  (get_task_context/inspect_worktree_status) for thread=T-NNN or Ref: T-NNN
  inputs before a disabled model is refused. All model-backend paths are gated;
  hoisting admission above prompt assembly is deferred to T-248 unification.
- 2026-11-15 - T-248 disclosures: (a) route.shared_failover_candidates (failover
  consumer, not a named entry) still ignores project flags - extending it needs
  test_failover.py, outside T-248's Allowed files. (b) state/project-models.json
  is ambient local state: tests exercising project_state-dependent code must
  pin the state explicitly, or a real deactivated platform on the host can leak
  into verdicts.
- 2026-11-15 - Memory: route.py owns the model-admission vocabulary
  (project_model_admission + project_state + executable_backend); new model
  entries should call these rather than re-reading project-models.json.
- 2026-11-15 - T-248/T-422 finding: empty-Model launches/chats on a managed CLI
  run the CLI's internal default under platform-check only while the catalogue
  declares no 'model' on any tool-named option (cli_default_model -> '' for
  devin/claude/codex/agy). A deactivated model id equal to that internal default
  can still execute on this path. Close by declaring a 'model' on tool-named
  catalogue options or refusing empty-Model execution whose resolved default is
  flag-deactivated. Bounded, disclosed.
- 2026-11-15 - T-423 disclosures: (a) ollama empty-Model paths stay
  platform-checked only - a local runtime's default resolves at run time, so no
  honest catalogue default exists; studio's post-gate recheck covers chat, a
  launch-side equivalent would need run_task.py scope. (b) --manual empty-Model
  launches on an undeclared default warn + record rather than refuse, because
  run_task.py's RoutingAdmissionTests fixture catalogue deliberately lacks a
  tool-named devin option (T-076 era) - if --manual should refuse, that fixture
  needs "devin": {"model": "swe-2-high"} via a follow-up with test_run_task.py
  in scope. (c) Windows flake sighting: test_dispatch_grant_becomes_worker_lease
  flaked once under load, passed standalone - same timing class as knowns.
- 2026-11-15 - Memory: model-options.json convention - the option named exactly
  after a managed CLI declares the CLI's own default via flat "model";
  cli_default_model, admission, studio chat and group_for(tool, None) resolve
  through it. New managed CLIs must declare a tool-named default or empty-Model
  launches refuse.
- 2026-11-15 - T-337/T-426 finding: register_task_pool still leaves orphan
  task/plan files if ledger.save raises AFTER the write loop (rollback covers
  only write-loop exceptions) - the same files-without-rows inconsistency,
  narrowed to the save window. Candidate hardening for a follow-up.
- 2026-11-15 - T-337 disclosure: a stale pre-existing T-NNN.plan.json is
  overwritten by a new batch and not restored on a later item's write failure
  (rollback only removes files absent before the call) - same exposure as
  before the change.
- 2026-11-15 - T-338 disclosures: (a) ledger._write_atomic writes a shared
  tasks.md.tmp name, so two concurrent savers outside the registration path can
  collide on Windows (observed FileNotFoundError/PermissionError in the
  lock-disabled race phase); the T-338 lock serializes the registration path's
  writers but other concurrent ledger.save callers remain exposed. (b)
  synthesize_tasks_from_chat computes a speculative _next_task_number outside
  the lock for draft stage topology - display numbering only, the real mint
  stays under the lock.
- 2026-11-15 - T-344 disclosures: (a) `save_project_state` (called from
  `_provider_probe` and `probe_capacity`) and `save_attached_project` do
  read-modify-write on JSON state files; concurrent mutating requests can
  interleave a lost update - write atomicity is T-264's scope. (b) the
  `data["local_free"]["suggested"]` payload still aliases the module constant
  `SUGGESTED_LOCAL_MODELS`; nothing mutates it and the cache now holds a
  private deepcopy - awareness only.
- 2026-11-16 - T-348/T-435 disclosures: (a) a `force` caller now joins an
  already in-flight same-key probe rather than launching a second one, and a
  force marker displaces a still-fresh entry while it leads - bounded wait,
  pinned singleflight design. (b) two TestCapacityHub tests
  (failed_leader_releases, follower_timeout) discriminate partly via
  white-box internals (the `event` marker shape and `_PLATFORM_PROBE_WAIT`);
  an equally-correct future refactor could break them without a behavior
  regression - test-strength note only.
- 2026-11-16 - new load-sensitive flake candidate:
  `test_scenario_quota_limit_recovery_simulated`
  (test_scenarios.ScenarioTests) failed once during T-348's integrated
  accept check - the fake-worker attempt stayed 'running' past the 30s
  wait_done window while the host was ~18x slower than normal (179-test
  studio suite took 2220s vs ~125s). Passed on the idle-machine retry;
  not yet added to the documented tolerant set, observed once.
- 2026-11-16 - test hermeticity gap (worker disclosure, T-345 att-2):
  `test_route.py` and `test_plan_route.py` read the REAL machine quota
  registry like pre-fix test_studio.py did - 6 tests failed while a real
  codex hold was active (all pass against an empty registry). They need the
  same AGENTFLOW_MACHINE_STATE_DIR isolation pattern. Not yet fixed.
- 2026-11-16 - studio.js UI caption gap (worker disclosure, T-260):
  `.agentsflower/studio/studio.js` still prints the static 'Graft local
  blast-radius active' caption and renderGraftOutput only shows
  res.output/res.error; backend payloads now carry graft_status/graft_error/
  fallback_files, so failures surface via res.error, but the caption itself
  does not label fallback. UI file outside T-260 Allowed files.
- 2026-11-16 - flake candidate: TestOriginEnforcement
  .test_post_null_origin_refused erred once with WinError 10053 (connection
  aborted) in a pre-change suite run; passed standalone and in the final
  suite. Single observation, load-related.
- 2026-11-16 - new fixture flake: test_studio.py
  ::test_register_pool_serializes_concurrent_mint (added by T-338) errored
  with FileNotFoundError on the temp project's state/tasks.md during
  T-257's full suite (931/1/6); passes in isolation and the file is
  unrelated to T-257's diff - a Windows temp-dir/concurrency race in the
  fixture. Added to the documented tolerant set; if it recurs on main it
  needs a fixture-isolation repair task.

- 2026-11-17 - IDE-spawned shells poison `devin` CLI auth checks: the IDE
  exports `ACP_BACKEND=windsurf` (+ `ACP_CLIENT`, `ACP_SESSION_ID`,
  `ACP_TOOL_VERSION`, `ACP_AGENT`), which makes `devin auth status` print
  "Not logged in" and fails `run_task.py` pre-flight inference probes even
  with a valid `credentials.toml`. Fix: launch all devin CLI / run_task.py
  calls with a clean env (`env -u ACP_BACKEND -u ACP_CLIENT
  -u ACP_SESSION_ID -u ACP_TOOL_VERSION -u ACP_AGENT ...`) or from a
  console outside the IDE; do not reflexively re-login. Details in
  `runbook/worker-recovery.md`.
- 2026-11-17 - `gate.py` preflight parses only the FIRST SHA of a Result
  `Change:` field (parse_shas): a comma-separated multi-commit `Change:`
  silently verifies only the first SHA and rejects a tester pinned to the
  tip. Keep `Change:` to the branch tip; list earlier commits in prose.
- 2026-12-05 - The WinError-5/32 os.replace flake class also applies to studio
  atomic state writes (T-264/T-449 `_write_text_atomic`); the established
  mitigation `machine_capacity._replace_retry` is applied there. T-264 Result,
  "Proposed memory updates".
- 2026-12-05 - Evidence-format trap behind the T-451 verify failure (from the
  T-452 worker): gate.py `evidence_tokens` treats every path-looking token
  after an `evidence:`/`evidence=` marker on a criterion line as a claimed
  path - a bare `N/N` count token or any slashed/dotted word there fails
  scope ("outside the task's scope"). Keep `evidence:` last on the line with
  only claimed path(s) after it, and name `.runtime` evidence files
  `<task-id>.*`. Tester Task Files should state both rules in Allowed files.
- 2026-12-05 - test_dashboard.test_demo_task_fields_match_pre_roadmap_build
  TZ fixture flake is reproducible under winter (DST-off) local TZ on this
  box (createdAt +02:00 vs +03:00, same instant), not only intermittent;
  fails identically on the c90676c baseline. Consider normalizing the
  fixture to instant comparison (T-449 Result, "Proposed memory updates").
  2026-12-06 escalation: this is now a HARD acceptance wall - `gate.py
  verify` and the integrated check fail on any nonzero check exit and the
  "pre-existing" tag in `done` does not unblock, so every developer task
  with unscoped full-suite Checks is unverifiable on this box. T-449's
  accept stopped on it (verify #2, sole failure); T-446 is next. Human
  decision pending in questions.md 2026-12-06.

- 2026-12-09 - the acceptance flake wall is broader than the fixed dashboard TZ fixture. On this Windows host repeated full-suite verify/integrated runs intermittently fail from temp-file locking (`PermissionError` in scenario temp fixtures), orphaned fake-worker process chains in `test_run_task.py`, WinError 10053 in studio origin tests, and load-sensitive fake-attempt timing. T-281 hit four such acceptance failures even though its exact artifact/full-suite input had passed twice and the trial-merge tree was byte-identical. Isolated reruns passed. If these recur on main, prefer a fixture-hardening developer task; do not treat environmental reruns as new product evidence.
- 2026-12-09 - carrier/merge-only task contract trap: `gate.integrated_problems` creates a temporary trial-merge commit with parents `HEAD` and the carrier SHA. A structural artifact check that always expects the original artifact as second parent passes in the artifact worktree but fails the integrated check. Write such checks context-aware: enforce second-parent shape only when HEAD is the artifact commit; otherwise enforce exact tree/content equality.

- 2026-12-09 - devin swe-2-1-high one-shot workers sometimes emit only a short plan/assumption and exit 0 without using tools or writing a Result (observed on T-471 attempt 1 and T-266 attempt 1). The launcher honestly records exit 0/completed because the CLI exited cleanly; the orchestrator must treat an empty Result + unchanged branch as a no-op implementation attempt and relaunch after the lock clears. Later attempts on the same tasks did execute normally. Do not mistake the plan text for progress.
