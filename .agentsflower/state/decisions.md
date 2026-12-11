# Decision Log

## 2026-12-11: Stage-10 release bookkeeping batch sweep

1. Stage-10 repair contracts deliberately kept narrow `Allowed files`; when a repair touched template-owned tools, dashboard/Studio files, docs or tests, the bookkeeping files were often outside that contract. Workers disclosed this in `Found, not fixed` rather than widening scope themselves (for example T-269 and T-354). Decision: T-376 performs one pool-tail sweep instead of rewriting accepted task history or manufacturing per-task release commits.
2. The sweep enumerates the Stage-10 merge commits reachable from `main` after the 2.18.2 repair release, groups the landed work by coherent feature area in `CHANGELOG.md`, cites only merge commits that exist on `main`, bumps `.agentsflower/VERSION` once to 2.19.0, and synchronizes the README version badge. Carrier-integration merges are recorded with their main landing merges; unmerged work is not claimed.
3. This is the recorded deviation from the normal rule that a protocol, role, tool or dashboard change carries its own changelog/version/decision bookkeeping: the individual Stage-10 contracts did not carry those files in `Allowed files`. It is a batch exception for this already-landed pool, not permission to omit bookkeeping in future contracts.
4. Rejected alternatives: retroactively editing accepted Results or git history (audit corruption), one version bump per repair task (release-number churn without a separately installable release), and leaving the landed pool undocumented (the original defect). Future template-facing contracts should either carry the bookkeeping files when release-facing behavior changes or explicitly serialize a release-bookkeeping successor.

## 2026-12-11: No-content closure carrier for the already-merged T-282 cleanup artifact

1. T-282's substantive cleanup artifact `7bdfbf8afe0d454643abc97a37acd462f8bee500` was already merged on main after the endcheck-required evidence relocation, and both exact-SHA testers T-474/T-475 passed it. `gate.py verify` then passed the full suite twice on that unchanged input (#3 and #4). Repeated `accept.py` integrated runs failed only on the documented Windows environmental flake wall, not on a T-282-caused defect.
2. Decision: reject T-282 to successor T-476, a scoped no-content closure carrier. Because the artifact was already merged, the carrier was forbidden from editing files or creating an empty ceremonial commit; its `Change:` is the exact inspected carrier/main HEAD `5ec419975be6fab059f6827fa839c7997af96dd7`. Its checks were limited to artifact ancestry, byte-for-byte carried-evidence identity, machine-readable post-validation pass, and diff hygiene. The independent evidence remains the done exact-SHA pair T-474/T-475.
3. Rejected alternatives: endless full-suite acceptance retries (expensive, no new evidence, contrary to the project rule); direct ledger closure bypassing `accept.py` (weaker audit); weakening the gate or test contracts in chat (forbidden); re-running or mutating the already-completed cleanup (unsafe and unnecessary).
4. This precedent is narrower than T-471: use a no-content carrier only when the verified artifact is already fully merged and the carrier branch introduces no diff. If any content still needs landing, use a real merge-only carrier with a worker-created merge commit.

## 2026-12-09: Scoped merge-only carrier evidence for the T-281 acceptance-flake wall

1. T-281's artifact 7d1328a was not re-merged directly after four acceptance attempts. The artifact itself and the trial-merge content were byte-identical (tree `0f904a40eeab024285dd94802158adb82faa5ffb`), the exact-SHA pair T-469/T-470 passed, and the full suite had already passed twice on that input; repeated acceptance failures were unrelated Windows temp-file/process-timing flakes. Repeating the green whole suite again would have violated the project rule against re-running an unchanged green suite merely to fight the environment.
2. Decision: reject T-281 to merge-only carrier T-471 and use scoped, deterministic Checks: the focused Stage-9 regression test, exact tree/parent validation, and `git diff --check`. This was not a bypass of independent evidence: `Independent check` cited only the done exact-SHA testers T-469/T-470, and the carrier was forbidden from editing content.
3. Rejected alternatives: endless full-suite acceptance retries (expensive, environmentally nondeterministic, no new evidence); a blanket flake-tolerant full-suite wrapper (weaker and harder to audit); direct merge in the orchestrator chat (strictly forbidden); a gate-semantics change without a human-approved template task.
4. Carrier-contract lesson recorded for future work: an integrated trial commit is temporary and has parents `HEAD + carrier SHA`, so artifact-parent assertions must be conditional on actually standing at the artifact commit, while the integrated check should assert content/tree equality.

## 2026-11-15: Copyright line transferred to AgentsFlower | Vladimir Chernetsov

1. **LICENSE copyright (human instruction, 2026-11-15):** the MIT `LICENSE`
   copyright line changed from `Copyright (c) 2026 AleksandrPankin` to
   `Copyright (c) 2026 AgentsFlower | Vladimir Chernetsov` on `master`
   going forward. Rationale: the project became independent — the sole
   source authority is `agentsflower/agentsflower` per the
   source-authority rule in `AGENTS.md`.
2. **History intentionally not rewritten:** the old line remains in
   commits prior to this change as the factual record of that period.
   A `git filter-repo`-style rewrite was rejected: it would re-SHA every
   commit, invalidating all `Verifies: T-NNN @ <SHA>` tester bindings,
   merge-commit references, and the Stage-10 evidence chain, and would
   require an unauthorized force-push to origin.
3. The `AleksandrPankin/AgentFlow` mention in `AGENTS.md` is kept — it is
   the source-authority rule itself (naming the parent repo that must NOT
   be used as an update source), not a copyright notice.

## 2026-11-11: Devin Orchestrator ownership of Stage 9 remainder and unlimited task time

1. **Orchestrator ownership (human instruction, 2026-11-11):**
   - The Devin native session `solid-aardvark` is the AgentsFlower Orchestrator
     for all Stage 9 work that had not started; the releasing chat handed over
     the timed-out T-225 as well. It claimed the tick heartbeat as `devin`.
   - T-225 attempt 1 (session `mewing-writer`) timed out at the 3600s bound
     after completing C-01..C-04 and starting C-05; its uncommitted draft is
     preserved in its worktree and must be resumed in the same native session,
     never discarded or re-surveyed.

2. **Unlimited task time (human instruction, 2026-11-11):**
   - "Remove task time limits entirely and resume T-225." Mandatory/default
     per-attempt wall clock and cumulative task-duration caps are removed for
     managed workers (implementation: T-227); a user-selected positive
     `AGENTFLOW_WORKER_TIMEOUT`/`AGENTFLOW_TASK_TIMEOUT` stays an honored
     opt-in. Ordinary operation/probe/network timeouts are unchanged.
   - Rationale for sequencing: the old launcher always persists a bounded
     `deadline` (watchdog fallback re-bounds records without one), so the
     machinery lands first via T-227; T-225 then resumes under the updated
     launcher with no deadline. Rejected alternatives: resuming under the old
     launcher (bounded fallback would kill it), a bootstrap that fabricates a
     far deadline ("merely increase the cap" is forbidden), folding the
     machinery change into T-225's contract (unlimited would still be needed
     before it landed).
   - T-227 was assessed by Jev: devin swe-2-high (option confidence 1.00,
     overall medium 0.57) - no human exception needed; the Stage 9 Devin-max
     exception stays reserved for low-confidence assessments.
   - T-227 merged at 3fc9bba after independent T-228 pass. Resuming T-225
     exposed a persistent User-level `AGENTFLOW_WORKER_TIMEOUT=2400` (T-223-era
     scaffold) that bounded attempts 2-3; it was removed, and because the
     running Devin host inherited the old value, launches from this session
     pass `AGENTFLOW_WORKER_TIMEOUT=0` (documented unlimited) until the host
     restarts. Attempt 4 runs unbounded with `-r mewing-writer`.

## 2026-10-24: Stage 7 Studio Local Web UI, Graft On-Demand Auto-Installation and Specialized Skills Ecosystem

4. **Strict Conductor / Chat Boundary vs Autonomous Worker Execution:**
   - Human instruction: strict prohibition of writing or editing code directly inside the chat/IDE orchestrator session. The chat exists solely for high-level discussion, contract formalization, and human authorization.
   - Decision: All implementation, refactoring, and fixes must be executed exclusively by autonomous AgentsFlower worker roles (`developer`, `tester`, etc.) in isolated task worktrees via `run-task.py` or `dispatch.py`. Conductor must never execute code changes directly in the main session.

1. **Graft On-Demand Global Installation via npm `--ignore-scripts` (T-117, T-118):**
   - Human instruction: approved automatic installation of Graft directly from code on first invocation if missing.
   - Decision: `graft.py` checks for `graft` CLI in PATH or local npm prefix. If absent, runs `npm i -g @nanonets/graft --ignore-scripts` with subprocess capture, automatically sets telemetry to disabled (`graft telemetry disable`), and uses WebAssembly bindings without requiring node-gyp, Python C++ build tools or administrator elevation.
   - Verified across 10 deterministic unit tests in `test_graft.py`.

2. **AgentsFlower Studio Local Web UI Architecture (Stage 7 / T-121):**
   - Human instruction: approved modern Local Web UI with cutting-edge UX/UI design and modern frontend practices instead of WPF.
   - Decision: Studio is implemented as a lightweight local server (`.agentsflower/tools/studio.py`) using Python standard library `http.server` with zero external pip dependencies.
   - Frontend (`.agentsflower/studio/`) crafted with pure vanilla reactive components, dark mode aesthetic (`#080c14`), glassmorphism, responsive grid, visual Kanban task board, multi-project discovery (`machine_capacity.py`), task specification modal, and live AST knowledge graph query explorer.
   - Launched with simple CLI: `agentsflower studio [--port 8888] [--open]`.

3. **Specialized Skills Ecosystem & Domain 9 `geo-seo-audit` (Stage 7 / T-123, T-124):**
   - Human instruction: proceed directly to Stage 7 and Specialized Skills Ecosystem.
   - Decision: Created `.agentsflower/skills/` directory registered as template-owned (`install.py`), populated with 9-domain taxonomy (`INDEX.md`) from T-113 research.
   - Built Domain 9 skill `geo-seo-audit`: comprehensive audit and scoring tool (`scripts/geo_audit.py`) assessing semantic HTML, Schema.org JSON-LD microdata, OpenGraph tags, llms.txt drift, and computing a 100-point AI Citability Index.
   - Verified with unit tests in `test_skills.py`.

## 2026-10-23: Full architectural rebranding to AgentsFlower and Graft evaluation

1. **Rebranding to AgentsFlower (T-114, T-115):**
   - Human instruction: complete transition to AgentsFlower.
   - Migrated repository workflow folder from `.agentflow/` to `.agentsflower/`.
   - Rebranded package to `agentsflower-sdlc` (`pyproject.toml`, `setup.py`), primary CLI command to `agentsflower` while keeping `agentflow` as backwards-compatible alias.
   - Updated installer `install.py` to target `.agentsflower/` by default while gracefully upgrading legacy `.agentflow/` targets and upgrading markers (`<!-- agentsflower:begin -->`).
   - Established `https://github.com/agentsflower/agentsflower` as the official remote authority.

2. **Integration of Graft Codebase Knowledge Graph (T-116, T-117, T-118):**
   - Human inquiry on Graft value: analyzed AST/Tree-sitter knowledge graph engine (`@nanonets/graft` / `trailhq/Graft`).
   - Identified major value: (a) 60-80% token savings for worker sessions in isolated worktrees via local symbol queries instead of blind greps; (b) automatic blast-radius impact analysis for Orchestrators populating `## Files` in Task Files; (c) multi-project indexing for AgentsFlower Studio.
   - Added roadmap tasks T-116 (Spike), T-117 (MCP/CLI Integration), T-118 (Verification).

## 2026-10-21: Mandatory dynamic platform and model rotation based on live availability

Human instruction: waiting for external platform limit resets (such as Antigravity quota hold until 22:09Z) is rejected. The project must implement and rely on automatic rotation of platforms and models based on availability and capacity.
1. `tick.py`: Backup routing (`use_backup`) is enabled by default (`AGENTFLOW_BACKUP_ROUTING` defaults to `on` instead of `off`) so that an unstarted task whose primary tool/quota is limited or has no free slot automatically switches to its evaluated backup without manual intervention or waiting for limit expiry.
2. `gate.py`: `paths()` handles comma-separated file lists (e.g. `- AGENTS.md, CLAUDE.md (...)`) and strips trailing punctuation, preventing false verification rejections on multi-file allowed bullets.
3. `route.py`: When the first candidate in `order` has low confidence (due to variable reasoning effort uncertainty), evaluate subsequent candidates in the policy order (including fixed-tier catalog models from `devin models list`) to select an adequate candidate with high confidence rather than stalling on `low-confidence`.

## 2026-10-21: Re-scope T-036 and use the full Devin CLI model catalog for high-confidence routing

Human instruction: approved Option C for T-036 / T-066 routing ambiguity with full Devin CLI model availability.
1. Re-scope T-036 into smaller, focused tasks with lower assessed complexity
   (core instructions/protocol, shipped features docs, user guides/Russian parity)
   to eliminate the top-tier effort wobble.
2. The authority for available models is what is live and available in `devin models list`
   in the Devin CLI (encompassing swe-2, claude-opus-5.5, claude-sonnet-5.5, gpt-6-astra,
   gpt-6-sol, gpt-6.1-sol, gemini-4-argon, gemini-3.8-flash, deepseek-v4-pro, kimi-k3,
   and other supported families). In case of ambiguity, uncertainty, or low confidence
   on a particular option, Jev/routing must evaluate the other available models from
   the CLI catalog to identify a candidate with higher confidence rather than halting.

## 2026-10-20: Jev-led model selection inside the preferred CLI; Devin Argon option

Human instruction: update the Devin model pool (Devin carries gpt-astra and
argon families too), record recommended options per assessed tier, and let
Jev's own values drive the model/effort decision while platform availability
stays honored (today only Devin is usable; codex/claude CLIs stay statically
excluded and agy holds until ~2026-10-21).
Decided: `devin-gemini-4-argon` (low/medium/high variants, 1M context) joins
the pool per the recorded 2026-10-18 instruction, capped at <= high
requirements - its strongest variant reaches only high, so xhigh+ stays with
astra, opus or swe-2-max. A new `recommended` map (tier -> ordered options)
is shown to Jev as `recommended_for` on each criterion and applied by
`admission_order` only to break probability ties and order unranked
candidates; the ordering is preferred CLI group -> Jev probability ->
recommended -> name, so Jev's ranking picks the model inside the preferred
CLI and the floor option loses its dedicated first rank (it still lifts the
requirement effort). The live Devin catalog was not queried (CLI
unauthenticated): verify argon ids against `devin models list` when logged
in. Rejected: crediting argon-high for xhigh+ requirements (human chose the
<= high cap) and a strict recommended-first order (human chose Jev-leads).

## 2026-10-18: Urgent stalled-work repair and scoped routing exception

Subsequent read-only diagnostics identified the stop actor: Devin session
maddening-museum (background Orchestrator) invoked T-040 --stop, then relaunched
at 04:48:42Z. Its public commentary cited post-suspend recovery. Windows System
events independently confirm Kernel-Power 506 (Idle Timeout) at 04:49:19 Moscow
and 507 (Lid) at 07:45:24. Thus most of the first attempt's apparent three-hour
duration was standby, not model execution. Do not diagnose a hung model from
the attempt text log alone: Devin session metadata showed continued tool calls
even while that log had no new prose. T-080 adds a process-scoped idle-sleep
guard; never change global power plans or override deliberate sleep/lid policy.
The human explicitly extended the swe-2-max exception to T-080 and its
independent tester in response to the scoped question in this chat. Persisted
T-080 assessment request req_01a14d6b07c67795ba87831f8ed31bc4 remains low
confidence (0.41); the exception is not relabeled as Jev evidence.
On 2026-10-18, the human similarly approved Option B for T-075 (independent
tester for T-074 @ 5a6510c): a scoped auditable exception for Devin swe-2-max.
Persisted assessment request req_01a14dab3ab875c5b09fa66a87ab71ed remains low
confidence (0.48); the exception is auditable and distinct from Jev evidence.
The human also instructed on 2026-10-18 to include Devin's Gemini 4 Argon
(`gemini-4-argon`, variants low/medium/high, 1M context) into the pool of
top-tier models in `.agentflow/docs/model-options.json` (`devin-gemini-4-argon`)
for very complex, high-reasoning tasks; update model options and remove the
legacy negative assertion in test_quota_groups.py during routing integration.

Human requested diagnosis, urgent correction and forward task progress instead
of hours-long retries. T-040 attempt 1 was explicitly stopped at 04:48:11Z
(the old stop record has no actor/reason beyond --stop); attempt 2 was started
by another coordinator at 04:48:42Z. For coordinated repair, this session
stopped the conductor and its background Orchestrator, then stopped T-040 via
the launcher, preserving its worktree and a binary diff in ignored runtime
storage. No external project is in scope.

T-072 repairs deadline enforcement and observability. Jev request
req_01a14d63b45d728a92f052c5bcdc3348 selected Devin but effort confidence was
0.29. The human explicitly approved swe-2-max for T-072 and its independent
tester in this chat; this is a scoped auditable exception, not Jev certainty
or permission to bypass provider holds. T-072 launches with a 900-second
attempt cap. Preserve all earlier task history; never reset it to conceal a
budget stop. Split remaining T-040 work into independently checked bounded
deliverables before restarting it. Do not blindly relaunch a user stop.

T-072 attempt 1 reached its 900-second cap while the mandatory full suite was
still running (11 focused watchdog tests had passed). Attempt 2 resumes the
same Devin conversation joyous-number via the CLI's --resume flag, with the
preserved draft; do not pay for another full architecture read. Its configured
supervisor ceiling is 1200 seconds for finishing checks and recording the
artifact, not an unlimited extension. This operational adjustment was reported
to the human. Remaining routing delivery is T-074 core -> T-076 direct launch
-> T-078 automatic scheduling/reports, after T-072 and T-080 repair. Original
T-040 is cancelled as superseded, never marked done without its criteria.

## 2026-10-17: Contract-authoring rules learned from two scope rejections

- Allowed files must declare the whole `git diff main...HEAD` file set,
  including the inherited base when a successor branches from an unmerged
  commit - scope verification diffs the branch, not the delta commit.
- One path per bullet: the parser takes the first token of each line, so a
  comma-separated list or a trailing "(note)" becomes a literal path that
  matches nothing.
- `Depends on:` may only point at `done` tasks; when a predecessor is
  rejected, unstarted successors re-point at the accepted successor task.
- A Do-not-touch path that contains an allowed path trips the overlap check;
  exclude other Task Files via the `t-*.md` glob, not the whole tasks/ dir.

## 2026-10-17: 2.12.2 lifecycle trust round 2 - fixes T-029's confirmed defects

Every runtime-state reader now validates the shape it depends on: wrong-shaped
or empty tool-limits/heartbeat/attempt/verify records are diagnosable errors at
read time, never "no limits", "no live orchestrator" or "no evidence"; a
malformed heartbeat blocks an orchestration claim (--force still takes over).
Acceptance is bound: ledger.py set --status done requires a verify record
naming the task, the last attempt number, the current requirements hash and the
full artifact SHA, with that attempt exited - a stale PASS cannot accept;
legacy records bind only what they carry (the file plus the artifact). A live
pid whose start identity is unconfirmed keeps the task locked: --stop refuses
instead of killing a possibly reused pid or freeing the lock, --status reports
blocked, tick surfaces a need; verified stop or verified identity releases.
machine_capacity._alive uses the same pid + recorded start identity rule on
every platform. route._log and tasks.md writes are atomic. Adopted from the
accepted T-050 Result; the round-1 codex+devin reviews found the defects and
the devin round-2 review proved the fixes live.

## 2026-10-17: Mandatory assessed-adequacy routing adopted; task pool extended

New explicit human instruction (runtime file
tasks/.runtime/required-routing-policy-2026-10-17.md) supersedes default-only
worker routing; imported into docs/project-rules.md "Mandatory assessed-
adequacy routing". Created docs/model-options.json (project-owned) from the
pilot's proven schema plus this project's policy and per-family quota_group
fields (agy-gemini vs agy-claude-gpt) matching the machine registry's scoped
holds. TypeSafe key-file variable validated by existence only; first real
route.py call succeeded (jev-1.13.0).
Jev assessments (all persisted in .runtime/T-NNN.route.json): T-028/030/032/034/
036/040/044 -> devin-swe-2 at max effort (swe-2-max), family confidence
0.89-0.97, hard complexity; T-038/042/046/048 -> swe-2-high adequate. Headers
set to the assessed adequate model; T-046/T-048 lowered from a guessed max to
the assessed high (adequacy floor is a minimum, and the policy prefers the
cheaper sufficient tier).
T-028 keeps its running attempt on swe-2-high: it launched before the mandatory
policy (recorded, not retro-fitted), already committed 2c58157 and entered
Result-writing when the policy arrived; per instruction, sufficient in-flight
work is not stopped for paperwork - adequacy is judged by its independent
exact-SHA tester, and any successor runs the assessed model.
New approved contracts: T-040 routing enforcement (depends T-034, inserted
before T-036 so the docs task covers it), T-042 clickable mockup (independent,
parallel-safe), T-044 data layer -> T-046 UI -> T-048 integration (after T-038
and the human's mockup selection; tester IDs reserved odd-after-developer).
Launcher/env verified: Task File Model wins over AGENTFLOW_DEVIN_ARGS via
remove_overridden, so a stronger declared model cannot be silently downgraded
by the swe-2-high machine default; process-level override clearing not needed.

## 2026-10-17: Stage 4 bounded cycle outcome and Stage 5 decomposition

Drift audit (upstream.py --check): every installed project sits at 2.11.8
behind 2.12.0 - version lag only - except Transcript Youtube site\code, which
carries two generalized upstream candidates (tools/limit_detection.py,
tools/quota_groups.py + tests). They address the known tool-wide-limit
conflation and regex-only limitHit false positives; adopted into Stage 5 task
T-030 instead of copying file-by-file, because the plan asks for generalized,
documented mechanisms.
Pilot rollout to WatermarkRemover done inside the authorized cycle
(master@3fa1efb): 2.11.8 -> 2.12.0, dry-run first, local untracked files
preserved, stale env handover files removed per 2.11.11 migration, installed
suite 204 pass. Its conductor was already dead and was not restarted.
Stage 5 decomposed into six serialized developer tasks (T-028/030/032/034/036/
038) mapped 1:1 to improvement-plan sections 1-6, each requiring an independent
tester. Serialization is deliberate: every contract touches CHANGELOG.md and
VERSION, and the human asked for serialized release metadata.
Continuation policy applied to machine config only (never template code):
AGENTFLOW_ORCHESTRATORS=devin, AGENTFLOW_DEVIN_ARGS=--model swe-2-high, worker
timeout 2400s, model probes on; conductor restarted with no active writers.
Rejected: leaving codex first in the orchestrator list (would route background
handover to a conserved tool) and editing conductor.ps1 for machine config.

## 2026-10-17: Runtime baseline accepted and continuation assigned to Devin

T-022 exact 0420265a1e2a5a35136f3b80039adc2bb8a5a177 independently passed T-023
and all four acceptance checks (158 full-suite tests), merged as 2.11.11.
Registry replacement now retries only transient Windows 5/32 within a fixed bound,
preserving atomicity/old state on permanent failure. Conductor handover uses
CurrentUser DPAPI-encrypted in-memory argv; no plaintext env file, legacy file
removed. This avoids pwsh-7.4-only Environment APIs and keeps the 5.1 fallback;
live handover tested on pwsh 7, 5.1 path statically reviewed, not a live claim.
Exact documented rebuild sentinel nothing no longer reserves a shared resource.
T-009 CI configuration was reviewed, but its old-branch acceptance failed a known
test_route baseline case; rejected to merge-only T-026 after repaired main. No
CI semantics are changed or tests waived. T-003/T-010 now depend on T-026.
Delegate the approved mechanical continuation to Devin background Orchestrator
after releasing this root holder; root observes without a second memory writer.
Use Devin-only background platform preference, explicit inference opt-in and
bounded worker attempts. Other platform quota data stays in runtime. No approval
to push, publish, create an unverified release tag or bypass independent checks.

## 2026-10-17: Approved implementation choices for the remaining release pool

These are approved design constraints, not claims that implementation has passed.
T-003 packages generated installer-owned resources from the single .agentflow
source, excludes project memory/settings/tasks, and keeps source/project CLIs
stdlib-only. Built-wheel/sdist checks must work outside the checkout. Distribution
name may be agentflow-sdlc; no PyPI publication is claimed or authorized.
T-005 uses published official mcp 2.3-compatible SDK (PyPI declares Python >=3.10),
optional extra only, no custom JSON-RPC fallback. Mutating acceptance tools are
startup opt-in, not caller authentication. Merge client config without overwrites;
verify Claude/Cursor actual config paths rather than claiming identical discovery.
T-007 uses route_report as the sole metrics provider, honest denominators/history,
unknown missing tokens/cost/context savings, English UI default and marked demo
data. Preserve layout and take snapshot; screenshot must be a real browser capture.
T-010 preserves Russian guide, adds English public docs/Mermaid/dated maintainer
product snapshots and prepared 2.12.0 notes. No invented URLs, unique-user sum,
remote green jobs, published package or verified release tag. T-011 is final LOCAL
preparation review; remote nine-job/macOS proof is a separate release gate after
the human's promised manual push. Do not block local implementation on that gate.
Background Orchestrator may implement/accept this approved scope through existing
gates and write verified facts in handoff/session-log. New design/scope/security
decisions beyond these constraints go to questions.md for the human; no push or
production approval may be inferred. Intermediate patch releases get these dated
design records plus exact task/result evidence; final verification facts remain
explicitly separate from the design approval.

## 2026-10-17: Execute the entire approved public-release pool

Human directs testing and all remaining queued work, then asks to check progress.
Treat this as approval to execute the agreed v2.12.0 scope, not only the previously
registered launcher tasks. Prepare the nine-job CI now and continue all local
features without waiting for macOS; actual remote/macOS results remain an external
release gate and human performs push/publication. Cancel obsolete T-018 placeholder
in favor of T-009 CI and final release evidence. Work on this repository only.
Add T-022 for recurring registry reliability and conductor secret handover, then
T-003 package/CLI, T-005 MCP, T-007 English metrics/dashboard, T-010 public docs;
independent Tester contracts are created for exact result SHAs. Shared release
metadata ownership makes these feature tasks sequential; CI can run independently.
Fresh Devin inference failed solely on untrusted probe cwd; direct read-only/auto
call with explicit respect-workspace-trust false succeeded. T-024 is a narrow
native Codex manual-adapter bootstrap (launcher created worktree/baseline), followed
by independent review, so model checks are retained rather than bypassed. Conserve
Codex; use Devin for the remaining pool. Do not start the old conductor's unsafe
plaintext handover until T-022 repairs it; live Orchestrator coordinates meanwhile.

## 2026-10-16: Verify Windows hardening and hold Unix acceptance

T-015 independently failed T-014 despite 149 green tests: custom catalog/auth
could masquerade as inference, heuristic argv masking missed short secrets and
the worker env JSON reserialized raw config. Rejected to T-016, preserving source.
T-016 produced 1e0bd876a4c3247416f6ccc3dd9c89970a36d695: built-in-only opt-in
model inference, hash-only operator argv evidence, spawn-only worker environment,
probe tree timeouts, hermetic test_route fixtures and nonzero-exit limit detection.
T-017 independently passed local criteria and 151 tests on Windows; overall
unverified solely for real Linux/macOS coverage. Accepted the review via accept.py,
not the product. Per non-pass lifecycle reject T-016 to blocked T-018 for actual
Unix evidence. No source candidate merged or pushed. Human must choose Unix hosts
or CI prepared for manual push; do not silently waive the coverage gate.
The old main launcher falsely set limitHit on successful quota-discussion reports.
Fresh model inference / later successful sessions disproved those observed limits;
corrected through tick.py with explicit administrative one-minute cooldowns, not
raw registry edits. The candidate contains the regression fix; main does not yet.
Conductor's separate plaintext env handover is pre-existing and outside ownership;
record it for a separate bounded security repair before public release.

## 2026-10-16: Record bounded launcher review without accepting missing guarantees

T-012 successor recovered on Devin swe-2-medium after Devin high made no repair
progress and agy Opus exhausted quota. Separate Sonnet and GPT-OSS probes also
returned RESOURCE_EXHAUSTED; Gemini was already unavailable. Keep quota evidence
and reset timing in runtime, not a claim that catalog presence proves resources.
T-012 produced 87de72c: noninteractive agy Tester, streaming, 1200-second enforced
worker timeout/tree termination, PID identity checks and isolated fixtures.
T-013 independently ran all checks: 147 tests pass on Windows 10/Python 3.13.
Its unverified verdict is accepted as a completed review, not code acceptance.
Reject T-012 to prepared T-014: selected-model inference is still unproven by
auth/catalog probes despite the Tester's pass label for AC-06; user requires the
stronger guarantee. Also close secret-bearing probe argv and visible-window rule
gaps. Linux/macOS behavior needs actual host/CI evidence; asked human for route.
Preserve unmerged 06b7e3a and 87de72c worktrees; no push/publication authorized.

## 2026-10-16: T-012 recovery to agy Opus

Devin attempt 1 copied the source port but made no repairs or Result for over
ten minutes. Stopped via launcher; staged draft preserved. Per stale-task recovery,
same scope/task/worktree continues on agy claude-opus-4-6-thinking after a fresh
ACCESS_OK inference probe. Update header only after the first executor stopped.
Current launcher already supports noninteractive developer agy; its broken
interactive Tester path is not used. Independent review can use Devin after repair.

## 2026-10-16: Recover hung agy Tester through a successor

Human authorized repair and continuation. T-002 attempt ran about 15h with no
Result/log; process used -i. Stopped via run-task.ps1 -Stop, preserving artifacts.
Reject T-001 to T-012 rather than change reviewed branch/header; cancel T-002 and
review successor SHA in a new task. T-012 preserves 06b7e3a and requires agy
print/streaming, enforced 20-minute default runtime and process-tree cleanup,
without weakening Tester permissions. Include regression and machine-env isolation
fixtures. Devin remains primary; agy Opus is intended for independent review.

## 2026-10-16: Use non-Gemini models through agy

Human authorizes using agy's Claude and GPT models, rather than excluding the
platform when Gemini is exhausted. T-002 selects claude-opus-4-6-thinking; a short
plan-mode inference returned ACCESS_OK before launch. Catalog also lists
claude-sonnet-4-6 and gpt-oss-120b-medium; probe them when selected for future work.
Do not equate separate Claude CLI availability with Claude-through-agy access.
Machine registry currently scopes the observed Gemini limit to agy:agy-gemini;
Opus remaining quota is unknown. No automatic substitution on exhausted quota.

## 2026-10-15: Authorize T-001 launch on Devin and decouple external projects

Human confirmed authorization to launch worker T-001 via Devin (swe-2-high).
Third-party and client projects (including Gemini to Word) do not influence or block
AgentFlow template tasks; template rollout into client projects will take place only
after changes and testing of AgentFlow are completed in this repository.

## 2026-10-15: Revise public release worker routing

Human directs maximum use of Devin, with agy as a limited secondary platform and
Codex conserved. T-001 now requests Devin swe-2-high. Recommend agy
gemini-3.8-flash-high for independent T-002, subject to fresh model/resource checks;
do not automatically fall back to Claude or Codex. Model catalog queries returned
these identifiers, but do not prove remaining quota or successful inference access.
This supersedes the initial Claude/Codex pairing below. No worker launch authorized
by this routing adjustment; T-001 stays blocked pending start readiness.

## 2026-10-15: Approve public release scope and prepare T-001

Human approved T-001 through T-011 for v2.12.0. Cross-platform scope covers the
Python launcher and CLI; Windows conductor/autostart remains Windows-only. Keep
PowerShell Checks on Windows and sh on Unix, stateful ledger and contract-owned
roles; fail closed for unsupported permission modes. Package template resources
inside the distribution. Use optional official MCP SDK, no custom protocol fallback;
privileged acceptance tools are opt-in and installer merges existing MCP settings.
Reuse routing evidence, mark missing metrics unknown and demo data explicitly;
dashboard defaults to English. Serialize protocol/version/changelog ownership.
Keep real Deployer flow and human-only push/release publication. Product figures
were supplied by the human as October 2026 observations; publication needs direct
source links. T-001 is prepared without authorizing a worker launch; recommended
routes are Claude opus/high for development and Codex gpt-6.1-sol/high for review.
No local model-options.json exists; model entitlement and remaining quotas are
unknown. Before every start check model access, available capacity and resource
observations; CLI presence/help is insufficient. Unknown quota needs an explicitly
approved bounded policy or another checked route; do not invent quota readings.
T-001 uses intermediate 2.11.9 release metadata; final release reserves 2.12.0.

Decisions about the AgentFlow template itself: why, and what was rejected. What changed per version: `CHANGELOG.md`. Add new decisions below; do not delete old ones without a reason.

## 2026-10-10: Human authorizes managed Team Mode

The human explicitly removed an inherited single-agent/no-worktree restriction
from an older project. AgentFlow projects may use orchestrated worker sessions,
parallel independent tasks and isolated task/test checkouts in configured locations.
Keep resource caps, file ownership and independent acceptance; workers do not
recursively delegate. Global Codex instructions and the pilot's project rules were
aligned. This changes local operating policy, not the released template runtime.

## 2026-05-21

### AI Project Memory

Decision: baseline memory files: protocol, handoff, current-step, decisions, known-issues, session-log.

Why: long AI sessions lose context, repeat old errors, and forget why decisions were made. A short handoff is the entry point; details live in specialized files.

## 2026-10-04

### Dashboard is template-owned, in `dashboard/` beside `tools/`

Decision: the human's read-only view (built from the ledger, Task Files, git) ships with the template as `dashboard/`, Russian interface (it is for the human; machine-facing files stay English), statuses mapped from the protocol's ledger words. Only sources are committed; `out/` and `versions/` are git-ignored. Local versioning (`snapshot.py`) stays so the dashboard can be changed and rolled back.

Why: it was crystallized on one real project and the entities and flow are the same in every AgentFlow project. `tools/` is for agents; this is for the human, so a separate folder. Rejected: shipping built pages (they are project data, not template).

## 2026-10-01

### Team roles and single memory writer

Decision: four roles, Task Files in `tasks/`, Task Ledger `state/tasks.md`. In Team Mode only the Orchestrator writes Canonical Memory; workers write only their Result.

Why: several sessions updating handoff and current-step in parallel create conflicting versions of project state. Workers need their role and task, not the whole history.

### One task = one branch + one worktree, mandatory cleanup

Decision: each developer task gets branch `t-NNN-slug` and a worktree outside the repository and cloud sync; the main folder stays on the main branch and belongs to the Orchestrator; after merge the Orchestrator removes the worktree and the branch.

Why: on an earlier project 36 of 37 task branches with worktrees merged; the real problem was 33 merged worktrees left behind. Rejected: a no-worktree rule (loses parallel work).

### Tool routing by fit and budget

Decision: the Orchestrator picks the tool per task from `roles/tool-routing.md` and the limits the human reports; the choice is written in the Task File and ledger.

Why: tools differ in strengths and token cost; spending the most capable tool on mechanical work wastes limits.

## 2026-10-03

Context: an audit against the First Principles Framework (FPF) found rules that the scripts did not enforce, overloaded status words, evidence that was overwritten, and template history mixed into project memory. FPF was used as a reference, not as a target: a principle was applied only where it fixed a concrete defect.

### Enforcement before prose

Decision: prefer code enforcement, then structured fields, then one canonical rule; no rule repeated across files.

Why: every audit defect of the form "the text says X, the tool does Y" came from a rule that existed only as prose. Rejected: more prompt instructions (more tokens, same gap).

### Review isolation instead of "read-only Tester"

Decision: the Tester works in a disposable checkout of the checked commit; the launcher compares the checked branch, worktree, and Task File before and after the attempt. Codex (sandboxed) is the first choice; Claude is a fallback guarded only by the end check.

Why: the Tester needs write access for test runs and its Result, so "read-only" could not be true; what matters is that it cannot change the artifact that is then accepted. Rejected: Tester only on Codex (no fallback when its limit ends).

### Production approval stays in the Deployer session

Decision: the Deployer asks the human in its own designated session and records `source=human target sha at`; the Orchestrator is not in the chain.

Why: an approval relayed by the Orchestrator was a record it could write itself. Rejected: an `approve.ps1` record file (an agent with a shell can write the file as well).

### Acceptance as an event, separate state families

Decision: one owner and one vocabulary per family (Task state, Process state, Outcome, role result, Stage state); acceptance is the ledger transition `review -> done`, allowed by `ledger.py` only after a passing `gate.py verify`. No separate "Decision" status.

Why: `done`, `failed`, `blocked` meant different things in five places. Rejected: a common `Claim` result for all roles (Developer, Tester, and Deployer produce different results).

### Pure logic in Python, side effects in PowerShell

Decision: `tools/gate.py` parses Task Files and runs preflight, end check, verify, and the Stage check; `tools/run-task.ps1` creates worktrees and checkouts and runs processes.

Why: with verify and attempt history the launcher would have become parser, verifier, state machine, and evidence store at once; Python logic is easier to test and is shared with `ledger.py`.

### Template-owned vs project-owned files

Decision: ownership list and install / update procedure in the protocol; `AgentFlow version` in `AGENTS.md`; the template's own `state/` and `docs/project-plan.md` are never copied; project tool notes live in Project rules.

Why: projects inherited template history as their own decisions, and updating `roles/` overwrote project edits in `tool-routing.md`.

### Language

Decision: machine-facing files in English; communication with the human in Russian, generated from the canonical rule, never stored as a second copy.

Why: Russian text costs about twice the tokens of English, and two copies of a rule drift apart.

## 2026-10-07: 2.2.0 - one `.agentflow/` folder, installer, lessons from a real Team Mode run

Why: installing 2.1 into an existing workspace collided with its own `tasks/`, `tools/`, `AGENTS.md`; the Watermark Remover
project ran Team Mode for two days with four tools and surfaced template defects (gate parsing the whole Task File,
undetected Claude session limits, Store-packaged pwsh not passing the environment, the Python Store stub, QuickEdit
pausing workers, manual multi-step acceptance going wrong) and missing guidance (Devin, Antigravity print mode, Codex
desktop-app path, limit-aware routing, merge-only successors, re-tests reusing evidence).
Decided: move everything into `.agentflow/` (the layout Watermark Remover adapted by hand), add `install.py` (marked
blocks, no deletion, dry run) and `accept.py` (stop at the first failure), and fold the fixes into the protocol, roles
and tools. Rejected: keeping the root layout (collisions); rewriting existing entry files (loses project rules);
supporting multi-repo workspaces now (tools assume one repository; recorded as a known limit).

## 2026-10-08: 2.3.0 - workspace mode

Why: the human's AIHomeDesign workspace holds five repositories and is not a repository itself; the human asked for
both a shared mode and the per-repository install. Decided: the workspace root becomes a memory repository that
tracks only AgentFlow files (default-ignore everything else, product repositories ignored); `workspace.json` lists the
repositories; tasks name them in `Repo:`; paths are workspace-relative so Checks read the same in the root and in a
task folder; acceptance does a trial merge everywhere first. Rejected: memory without git (no history, no dashboard);
git submodules (they change the product repositories); per-repository memory copies (two sources of truth).

## 2026-10-08: 2.4.0 - per-task model and TypeSafe routing

Why: the human pays for several tools with different free windows (Devin SWE-2 free until 2026-10-16, unused Codex
capacity) and asked to use TypeSafe AI to pick the model per task. Decided: a `Model:` line per task turned into tool
flags by the launcher; the project lists its options and a policy in `model-options.json`; `route.py` asks Jev one
choice question and only advises (threshold, exit 3 otherwise; `--apply` only before launch). Rejected: letting the
service choose silently at launch (the Orchestrator must see and own the choice); storing the key in the repository.

## 2026-10-08: 2.5.0 - TypeSafe by its official documentation (human)

The human asked to use the official TypeSafe documentation whenever TypeSafe is used. The 2.4 integration had been
built from the API reference, one primitive page and a third-party summary, and differed from the docs (text state,
one broad question, one 0.5 threshold, `jev-latest`, a proxy's variable name). Rebuilt to the docs and recorded the
rules and links in the template-owned `docs/typesafe.md` so every project and session follows them. Rejected: keeping
the single broad question (the docs ask for decomposition into atomic questions combined in code).


## 2026-10-08: 2.6.0 - Orchestration survives the Orchestrator session (human)

Claude Code sessions often end on a usage limit while every other tool still has capacity, and the whole project
stops. The human chose: a background Orchestrator acts only within the approved plan; notifications through Windows;
fallback order Codex, Devin, Antigravity. Built `tick.py` (mechanical steps without a language model, one-holder
heartbeat, remembered tool limits, next free orchestrator tool) and the protocol section with the limits of a
background session and `questions.md`. Rejected: a background session that may extend scope or decide for the human;
two Orchestrators acting at once.

## 2026-10-08: 2.7.0 - The conductor starts background Orchestrator sessions (human)

The human explicitly allowed a watcher that starts background Orchestrator sessions with full access by itself
(Claude Code's safety classifier had refused to write it without that permission). `conductor.ps1` is started and
closed by the human, uses the developer command lines of `run-task.ps1`, and stays inside the 2.6.0 limits: one holder
at a time, the approved plan only, questions to `questions.md`. Rejected: a hidden background process (the window is
how the human sees and stops it); retrying the same needs every round (cooldown, except after a usage limit).

## 2026-10-08: 2.8.0 - Conductor at logon, one instance, a panel and a shortcut (human)

The conductor cannot be started by an Orchestrator that has already hit its limit, so it must run before that. The
human chose autostart at logon through Task Scheduler with a guard against a second instance, a check in the
Orchestrator role, and a visible reminder: a desktop shortcut to a panel that shows and controls it. Rejected: a
Claude Code session-start hook (starts a conductor per session, depends on Claude); a hidden background service (the
human would forget it exists).

## 2026-10-08: 2.9.0 - Planned tasks wait for the human's approval (human)

In Watermark Remover the Orchestrator added two planned tasks as `ready` while the conductor ran; the conductor launches
every `ready` task whose tool is free, so they would have started before the human approved the plan. The human asked
to fix it in the template as a priority. Approval is now state, not memory: `ledger.py add` defaults to `blocked` with
`awaiting approval`, preflight refuses such a task, `ledger.py approve` releases it. Rejected: a separate status (every
tool and the dashboard know the current ones); relying on the heartbeat alone (it goes stale while the human thinks).

## 2026-10-09: 2.9.1 - End check ignores trailing blank lines; -Recheck

In Watermark Remover, Devin finished T-033 with a correct Result, but the attempt became `error`: the Task File had no
`## Result` heading and Devin appended it after an empty line, which changed the hashed header by one trailing newline.
Fixed in the hash (trailing whitespace is not content) and added `-Recheck` so such an attempt is not redone. Rejected:
editing the runtime state by hand (only the launcher writes it); a new attempt (an hour of work repeated for a formality).

## 2026-10-09: 2.9.2 - Result in the worktree copy is an end-check failure

In Watermark Remover, Devin (T-034) wrote its Result into the Task File copy inside its worktree and committed it; the
attempt ended `exited`, and only acceptance would have found an empty Result and a branch past `Change`. The end check
now reports both with the recovery steps, and the worker prompt names the exact file. Rejected: reading the Result from
the worktree copy (two sources of truth; memory would merge through a product branch).

## 2026-10-09: 2.10.0 - Per-tool parallel limit (project rule)

In Watermark Remover two Codex testers ran at once on Windows; their sandboxes kept rewriting the logon of the shared
sandbox account, Windows locked it and the user's own account (lockout policy, error 1909), and both testers lost
their environment. Parallelism is a machine fact, so it is a project Preflight rule `- parallel: <tool>=<n>`, checked
at every launch (also by tick.py and the conductor, which wait for a free slot). The default project rules ship
`codex=1`. Rejected: a global AgentFlow constant (other machines and tools differ).

## 2026-10-10: 2.11.0 - Shared machine capacity, effort routing, upstream sync (human)

Running two AgentFlow projects on one machine showed three gaps. Each project thought a Codex slot was free on its
own; `machine_capacity.py` now keeps an OS-locked lease registry shared per OS account (tool slots, worker PORTs,
limit reset times; pending-claim handoff and dead-PID cleanup). Jev routing picked a tool but not how hard it should
think; a third question plus `efforts`/`model_by_effort` maps a generic tier to the concrete CLI value. And
improvements made inside a project never flowed back to the template: `upstream.py` reports drift in both
directions, `template-source.json` remembers where an install came from, the conductor checks once a day, and a
change is generalized before it enters the template. Rejected: a central service (an OS file lock is enough at this
scale); auto-merging project diffs upstream (generalization is a judgment — the human reviews candidates).

## 2026-10-10: Consolidate instruction ownership (2.11.1)

Human-approved cleanup: platform-independent workflow and communication live in
the protocol; project-owned files hold parameters and engineering constraints.
Root entry points link to role-specific startup. Main-branch naming and ordinary
Orchestrator branches are explicit; historical installation data is not current policy.
The Codex global file holds personal defaults and points AgentFlow projects to their
installed rules. Task evidence and acceptance safeguards remain mandatory.

## 2026-10-10: Adopt structured explanation guidelines (2.11.2)

The human chose to make the reviewed explanation style part of AgentFlow rather than
one tool's global configuration. Communication leads with the conclusion, keeps terms
stable, defines new terms plainly, numbers procedures, and may diagram processes with
more than three parts. Suggested sentence lengths remain soft guidance because strict
limits can damage accuracy. Explicit HTML explanations are delivered as one
self-contained interactive file. Rejected: copying these rules into entry points or
making word counts mandatory.

## 2026-10-10: Launcher reliability

The human authorized lifecycle infrastructure repairs. Version 2.11.3 makes launcher issuance authoritative, omits empty live argv, audits unique commits and merge resolutions, and refuses invalid acceptance states before side effects. Failed handoffs remain issued with an error attempt for explicit recovery.

## 2026-10-12: Observe shared scheduling before changing launches (2.11.5)

Multiple installed projects need fair access to shared CLI capacity, and Jev routing must consider available platforms and primary/backup models. First add a cross-project dispatcher in observation mode: it reads each project's existing dry-run tick, simulates round-robin allocation with the machine registry, and records no grants or worker launches. Keep the current launcher and acceptance gates intact while the observation output is verified. Activation, Jev changes, routing statistics, and rollout to installations follow as separate tested stages.

## 2026-10-12: Keep primary and backup Jev choices (2.11.6)

Jev's choice probabilities provide a ranking among configured model options. Save the selected primary and the highest-ranked eligible option on another CLI platform as backup. Exclude a missing CLI or observed shared usage limit before the Jev call, but keep busy platforms in the ranking so the saved backup can be used when a slot is occupied. Tick changes only an unstarted ready Task File and ledger when the backup flag is enabled; account and model entitlement remain launch-time facts. Keep the flag off by default while the pilot validates routing evidence.

## 2026-10-12: Opt-in cross-project slot grants (2.11.7)

The shared registry owns short-lived ready registrations and grants, not task content. In active mode each project conductor registers its ready work, and the next eligible project in round-robin order receives a grant under the registry lock. The launcher atomically exchanges that grant for its usual lease, so the existing task gate and worker lifecycle remain authoritative. Keep active mode off by default until participating installations have been updated; old versions ignore grants. Rejected: a separate always-running dispatcher process, which adds another service and handover failure point on this single machine.

## 2026-10-12: Measure routing outcomes without claiming causal proof (2.11.8)

Jev needs feedback across comparable tasks. Record the eligible candidate list and provide a read-only report of recommendation, actual platform, backup use, attempts, acceptance, and elapsed attempt time, grouped by role and measured complexity. Planning receives an optional Jev recommendation independent of the user's chat model. Do not invent worker token use or cost, and do not label a one-task outcome as model-selection accuracy. A full goal text is not persisted in the planning route log; a hash and request ID are enough to correlate diagnostics.

## 2026-10-11: Unlink setup junctions before checkout removal (2.11.4)

A `Setup: - link:` line makes the launcher place a junction inside the checkout that points at the main
folder's copy. `git worktree remove` and a recursive PowerShell delete follow the junction and delete the
target's contents; installed projects repeatedly lost the main folder's `node_modules` this way whenever a
tester checkout was re-created or an accepted developer worktree was removed. The launcher and `accept.py`
now delete the reparse point itself before removing a checkout, which leaves the target untouched. Rejected:
copying instead of linking (wasteful per checkout) and documenting manual care (the failure kept recurring).

2026-10-15: Human explicitly confirms AgentFlow is an independently maintained project at vcherstar/AgentFlow. Source-authority rule belongs to this local template repository, not TuScript. Added mandatory rule in root AGENTS.md outside template-owned block: version/update authority is own origin and local development; parent/upstream repository requires explicit per-task request. Do not conflate parent's releases with this project's version. No remote changes or push.

2026-10-17: Human explicitly authorized pushing the completed local release preparation to Git. This supersedes the earlier human-only push restriction for origin/main; it does not authorize tagging, publication, deployment or changing remotes. Remote CI/macOS evidence remains required before public release.

2026-10-17: Human authorized sequential Stages 3-5 and documentation alignment; designated Devin swe-2-high coordinator/default workers with task assessment and fresh concrete agy Gemini/Claude/GPT resource checks before stronger routing. Task decomposition and execution approved within scope; details in project-rules.md.
2026-10-17: Human explicitly restricted further work to AgentFlow. WatermarkRemover must remain unchanged: no rollback of prior update and no further rollout. Supersedes prior pilot-update authorization. Validate installation/migration in disposable AgentFlow fixtures; external rollout remains out of scope.

2026-10-18: Human approved all three roadmap mockups: A (cards), B (journey), C (matrix). Implement a view selector to switch between all three. This resolves the single-variant selection gate for T-044/T-046/T-048; preserve implementation dependencies. Other layout details remain as in the mockups unless separately decided.

## 2026-10-18: Human prefers Devin through the reported unlimited window

Human explicitly prefers Devin for development, testing and orchestration and
reports no usage limits until 2026-11-01 (exact cutoff not supplied). Record
this as qualitative human-provided availability, never a fabricated measured
balance. Independent tests use fresh Devin sessions and exact-SHA checkouts;
this supersedes the generic other-CLI preference, not independence. Mandatory
Jev adequacy, model probes, wall-clock caps and actual provider holds remain.
T-074 is already running on Devin swe-2-high; conductor uses Devin swe-2-high.

## 2026-10-18: Combined urgent recovery accepted and queue resumed

T-080 c7cc37b was independently passed by T-081, then verified, checked on the
trial-merge result and merged as b40c934 (2.15.1). Full suite 372/0/3-skipped;
independent checks 8+14+49 and a real Windows execution-state acquire/release
probe. A new-main 372-test suite passed as well. T-072 was consolidated after
its actual 361-test green output; its gratuitous third full run was stopped,
not allowed to spend another budget. Exact source patches/evidence retained.

The developer used the old Result example; coordinator appended explicit
criterion prefixes before T-081 launch, copying the stated outcomes without
changing code/evidence or manufacturing acceptance. Gate evaluate then had
only the independent-review condition outstanding; independent review and both
acceptance stages subsequently passed. Temporary project rules and unstarted
contracts now use explicit colon/verdict lines; T-036 aligns the old examples.

T-074 final assessment req_01a14d94e7eb7c6db849d72843d5e45a selected swe-2-high
with medium confidence 0.66. Coordinator confirmed the bounded inherited-core
fit/floor match; selected-model probe passed at launch. T-074 now runs with
a recorded 1200s deadline and its own sleep request. Conductor restarted hidden
with one-minute rounds and Devin coordinator; no scheduled-task registration
or global power configuration was changed. Temporary maintenance helper
removed only after confirming the managed worker's own request was active.

## 2026-10-18: T-092 re-scoped (Option D); Codex and Claude CLIs reported without resources

The human resolved the T-092 routing question with Option D: re-scope the
tester for T-091 @ 0bf4ac0 to a fast-path re-check (T-085 precedent) - the
bulk of the artifact was already independently verified by T-083, T-086,
T-088 and T-090. The Orchestrator rewrites the contract and re-assesses; no
Routing exception header is needed. The low-confidence astra/xhigh
assessment is superseded by the narrower contract's fresh assessment, not
overridden.

The human further clarified that the Codex and Claude CLIs currently have no
usable resources and do not work. Both tools are statically excluded at
assessment time: docs/model-options.json now carries "until": "2026-10-17"
on codex-gpt-6.1-sol, codex-gpt-6-astra, claude-sonnet-5.5 and
claude-opus-5.5, and its policy text records the human report. This
supersedes the earlier "codex capacity conserved" wording and makes the
previously prose-only Claude exclusion deterministic. Devin-hosted families
(devin quota group, incl. devin-claude-opus-5.5) are unaffected; observed
agy holds remain honored. Restore by removing the "until" fields when the
human reports resources back.

## 2026-10-21: T-048 (2.15.10) roadmap dashboard assets and installer integration accepted

The wheel/sdist and install.py --update provably carry the roadmap dashboard assets and exclude dashboard/mockups/; documentation synchronized with shipped behavior; independently verified by T-111 on 051e7cf (all Checks and the full suite green; the required decisions.md proposal was supplied by the tester).

## 2026-10-23: T-066 (2.15.11) accepted, T-113 research spike merged, migration to github.com/agentsflower/agentsflower authorized

- T-066 accepted on commit 3c8d9e6 with independent tester pass T-112 (Windows background console hiding via CREATE_NO_WINDOW / -WindowStyle Hidden; Stage 5 closed).
- T-113 research spike completed on commit 025e696 mapping 9 engineering domains (including Domain 9: SEO & GEO, llms.txt, JSON-LD, Astro SSG).
- Remote origin migrated to https://github.com/agentsflower/agentsflower.git per explicit human instruction. Source authority updated in AGENTS.md.
- Dashboard topbar branded as AgentsFlower with active workspace path display.
- External product portfolio mentions removed from README.md to maintain strict repository scope.

## 2026-10-23: AgentsFlower 2.16.0 full rebranding (T-114, T-115) and Graft AST spike (T-116) accepted

- Full architectural migration from `.agentflow/` to `.agentsflower/` completed across codebase, entry points, tools, and package setup (`agentsflower-sdlc` 2.16.0).
- Backward compatibility preserved: existing `.agentflow/` project installations are detected and supported/upgraded transparently by `install.py`.
- T-116 Graft codebase knowledge graph spike accepted on commit 9fcc34e. Full specification `.agentsflower/docs/graft-integration-spec.md` details Tree-sitter AST integration, measured 67–89% token savings, zero-runtime-dependency sidecar strategy, and worktree isolation via external directory graph placement.


## 2026-11-11: T-212 (2.18.1) installer refuses ambiguous layouts before any write

`install.py` gained two entry guards, placed before Git initialization, project
registration and file writes: a plain install on a legacy-only `.agentflow/`
installation is refused (an update is required) and any install/update on a
target holding both `.agentsflower/` and `.agentflow/` is refused, naming both
directories. Previously a plain install on a legacy project silently created a
parallel `.agentsflower/` next to `.agentflow/`, producing exactly the ambiguous
dual layout. The legacy migration itself stays in T-210; until it lands,
`--update` on a legacy-only project keeps updating `.agentflow/` in place.

## 2026-11-11: T-224 (2.18.2) Stage 9 bounded core repair

Recovered the preserved T-223 draft and finished it as one core patch:
the installer migrates a legacy-only `.agentflow/` to `.agentsflower/`
(state, task contracts and runtime records move with the rename;
interrupted migrations recover; managed MCP entries re-point with
pre-write validation; the initial commit carries installed files only),
Jev responses are structurally validated with request-id provenance
before selection, the record keeps `selectedProbability` separate from
confidence and a selected candidate below ~2% caps the band at `medium`
(applied only via the new explicit `--confirm`), launch admission
rechecks the resolved identity, worker prompts name readable canonical
paths, Tester acceptance binds the full artifact SHA (a done Tester on
another change requests a fresh review), and stage checks audit both
layouts with explicit reviewed equivalents. Remaining
CLI/Windows/provider/discovery/package-script work is a separate task.
Migration: `install.py --update`; historical check commands are mapped
in `state/stage-check-equivalents.json` (see
`.agentsflower/docs/stage-revalidation.md`).


## 2026-11-11: T-225 (2.18.2) runtime and distribution repair completion

Finished the Stage 9 repair on top of the preserved T-224 core, keeping the
pending 2.18.2 release: routing confidence now follows the selected
candidate's own probability in route.py and plan_route.py (a divergent
policy pick can never borrow Jev's top choice confidence; the band floors
at `medium` so it stays confirm-only, covering the 1%, 2% and 4% cases the
old <2% cutoff missed); the worker process tree is recorded with start
identity before `taskkill /T` because taskkill orphans deep descendants
mid-kill (verified on this host: it killed the worker's parent and left
the sleeper alive) so the watchdog, `--stop` and timeouts reap
identity-verified leftovers and release the lease; check_package.py and
check_mcp.py verify the real `agentsflower-sdlc` distribution end to end;
worker preflight probes the resolved model/effort, rejects exit-0 error
payloads and classifies denied/held/unavailable/capacity outcomes so a
backup is admitted only after its own probe; conductor.ps1 prompts use
the actual layout and `-DryRun` writes nothing; provider probes treat
401/403 as unauthenticated, cached catalogues report `stale`, and
catalogue-only providers are excluded from executable fallback; the MCP
server registers the opt-in graft tools and marks mutability correctly;
registry/dispatch/drift tooling sees canonical and legacy projects, and
upstream check errors exit 2 separately from drift; manuals, slash
commands, role files and CLI usage name canonical paths with `--project`
shown in the position that works, while deliberate `.agentflow`/`agentflow`
compatibility names and historical records stay untouched.

## 2026-11-11: T-227 (2.18.2) removes mandatory task time limits; bounded mode is opt-in

Per the explicit human directive of 2026-11-11 ("remove task time limits
entirely"), managed worker attempts no longer carry an automatic deadline.
`AGENTFLOW_WORKER_TIMEOUT` (was 1200s) and `AGENTFLOW_TASK_TIMEOUT` (was 4h)
both default to unlimited; `0` is the documented unlimited spelling for either
knob and a positive value keeps the former bound semantics end to end.
Unbounded attempts persist `workerTimeout`/`deadline` as JSON null, so a
record written before the fields existed still resolves the bounded
`startedAt +` bound fallback and is never silently unbounded; the watchdog
reports and skips only records this version writes as null. Migration for
installed projects: run `install.py --update`; to keep a bound, set
`AGENTFLOW_WORKER_TIMEOUT=<seconds>` and/or `AGENTFLOW_TASK_TIMEOUT=<seconds>`
in the conductor/launcher environment — the previous implicit limits no
longer apply.

## 2026-11-12: Stage 10 process record - T-271 decomposition deviation

T-271 (MV3 CSP token rules) recorded a Jev complexity of 1.75 (Hard band) on
its enriched attempt-2 contract and was resumed without further
decomposition. The brief requires decomposition + child assessment for Hard
units. Rationale at the time: the attempt-2 increment was a bounded
single-file extension on a preserved artifact (6dceb97), not a fresh build -
but the rule keys on contract complexity, not increment size, so this is a
recorded deviation, not a compliant judgment call. Outcome: the artifact
(16eed0c) passed independent functional testing (T-304) and independent
review (T-305) at exact SHA; evidence stands. For all future Stage 10 units
the Hard-band decomposition rule is applied before launch, and requirements
are never lowered to fit a model.

## 2026-11-13: Stage 10 incident - tester Results lost, replaced by fresh verification

During contract batch-authoring, a bulk file-normalization step rewrote all
tracked task files; restoring them via git checkout HEAD -- discarded the
uncommitted canonical Results of six done testers: T-310, T-312, T-313,
T-314, T-316, T-318. Their .runtime/T-NNN.evidence directories survive and
the verdicts were real at acceptance time, but canonical Result text was
unrecoverable. Recovery: fresh replacement testers T-320..T-326 re-verify
the same exact SHAs (new sessions, detached checkouts, full procedure);
damaged rows stay done annotated VERDICT EVIDENCE DAMAGED.

Same sweep exposed a Goal-text defect in four generated tester contracts
(T-316..T-319): Verifies: carried the correct SHA but the Goal embedded
T-254's SHA. T-317 detected the mismatch, reviewed the correct artifact and
documented the superseded block - valid. T-319 reviewed only the wrong
artifact, so T-303's merge lacked a true independent review; T-326 now
re-reviews eaf6b23 post-merge (branch ref restored at the artifact commit,
required by tester preflight). Lesson recorded: verify Goal/Verifies SHA
consistency at generation; commit canonical Results promptly.

### 2026-11-13 — Watchdog managed-descendant kill defect blocks Stage 10 checks

- `test_worker_watchdog.WorkerWatchdogTests.test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease`
  fails intermittently on this Windows host: a worker-spawned descendant survives `kill_tree` despite
  taskkill /T, the identity-verified member sweep and `_job_terminate`. Reproduced by T-279's worker at
  base `cdd0683` in a pristine archive (3x), by the Orchestrator on live `main`, and inside T-269's
  accept integrated-check (halted the queue at 19:51 local). The same suite passed it in T-269's verify
  at 16:29Z — intermittent, likely load/timing-sensitive.
- T-279 (docs sweep) honestly reported the failure as a pre-existing host defect outside its Allowed
  files rather than claiming a false pass; its artifact `651e6f4` awaits acceptance once the suite is
  honest again.
- T-349 registered as the critical-path unblock leaf (files: run_task.py / test_worker_watchdog.py).
  Jev assessed Hard 1.99 at effort>=ultra — no catalogue option meets ultra — so T-349 was decomposed:
  T-350 (diagnose which of the three candidate mechanisms fires; evidence-only, no source diff) and
  T-351 (fix per the diagnosis). Both are the second consecutive case (after T-303's fixture isolation)
  where a host/environment defect gates the entire accept pipeline.
- Decomposition policy applied to remaining Hard units: T-234 -> T-337+T-338 (T-338 irreducible 1.98
  -> swe-2-max); T-238 -> T-339+T-340 -> T-339+(T-341+T-342); T-263 -> T-343+T-344 -> T-343+(T-347+T-348);
  T-265 -> T-345+T-346. All leaves Jev-assessed and confirmed (swe-2-max only where required effort
  >=max: T-338, T-348, T-351).

### 2026-11-13 — T-350 diagnosis landed; T-351 fix contract pinned to the confirmed mechanism

- T-350 (artifact `053ea9a`, evidence-only) confirmed **M-a + M-c jointly**: `_job_assign` reports success
  yet `Local\AgentFlow-Worker-<pid>` never persists on this host (spawned processes already sit in the
  host harness's job, `IsProcessInJob=1`), so `_job_terminate` is a guaranteed no-op; and `kill_tree`'s
  single pre-kill `managed_tree` snapshot misses a descendant still materializing, which then escapes
  the sweep, taskkill's own enumeration, and every backstop. M-b ruled out. Bonus fixture finding:
  `tool_version()` runs `fake-devin.cmd --version`, which falls through to `body` and spawns a stray
  sleeper tree that writes the shared `wd-child.pid`.
- Contract/gate conflict recorded honestly: T-350's D-02 required committed evidence, while the end
  check forbids worktree branches from committing under `.agentsflower/tasks/` (main-folder only). The
  8 evidence files are exactly what belongs on main as task records; the artifact stands as `053ea9a`
  and merges them. Future evidence-committing contracts should say "evidence files in the worktree,
  committed by the Orchestrator on main" or name the conflict explicitly.
- T-351 contract re-pinned to the confirmed mechanism: post-kill rescan enumerating `descendants()` of
  every recorded member (Windows preserves dead parents' pids in each live process's ppid, so a
  post-snapshot escapee still links to a recorded member), identity-guarded kill or survivor report.
  After pinning, Jev rolled medium 0.50 with required effort >=high — swe-2-high confirmed; the earlier
  swe-2-max reservation (made while the mechanism was undiagnosed) is superseded honestly.
