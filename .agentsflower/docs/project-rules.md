# Template repository parameters

## Stage 10 functional repair authorization (human, 2026-11-12)

The human authorized the complete 24-finding repair pool from the current-chat
audit. Scope and 53 small behavioral seeds are recorded in
`docs/stage10-functional-repair-brief.md`. The Devin Orchestrator registers the
contracts, assesses them with Jev, further decomposes difficult units, and
executes the pool through development, independent testing, separate review
on the exact SHA, and gate acceptance.

All development, testing and review use the Devin platform, preferring
`swe-2-high` or `swe-2-max`. Argon is an option for an irreducible task; Opus
is an option for an irreducible critical task. Each escalation needs its real
assessment, decomposition rationale and current access/hold check. Their
resources are severely limited; catalogue presence is not remaining quota.
Do not silently substitute other platforms or other model families.

Amendment (human, 2026-12-08): Devin-only is strict, not a preference - no
gemini, claude or codex CLIs and no agy/Antigravity at all, completing the
codex/claude exclusion. Inside the Devin CLI ALL available models stay
eligible: Jev scores every live devin family rather than a narrowed subset,
and among adequate options free models are preferred - the free tier reported
by the human on 2026-12-08 is swe-2.1 high/max and swe-2-flash high/max (the
live `devin models list` is authoritative, per the 2026-10-21 catalog rule).

The Stage 9 human admission exception ended with Stage 9. Do not reuse it
for this pool. Launch with `AGENTFLOW_WORKER_TIMEOUT=0` and
`AGENTFLOW_TASK_TIMEOUT=0` so stale inherited positive values cannot impose
a task deadline. Ordinary operation/network timeouts remain separate.

No push, tag, publication, deployment or external-project rollout is authorized.

## Unlimited task time directive (human, 2026-11-11)

The human explicitly instructed: "Remove task time limits entirely and resume
T-225." Mandatory/default task wall-clock and cumulative-duration limits are
removed - the continued T-225 attempt must run with no automatic deadline, and
the unlimited behavior is made consistent through the launcher, watchdog,
regression tests and docs (T-227). Ordinary network/operation timeouts are a
separate mechanism and stay. This supersedes the earlier mandatory positive
time caps (including the "task duration/attempt caps" wording below) for this
project's managed workers; non-time bounds (attempt, identical-failure and
tool-switch budgets, capacity, probes) are unchanged. A user-selected positive
`AGENTFLOW_WORKER_TIMEOUT`/`AGENTFLOW_TASK_TIMEOUT` remains an honored opt-in.

## Temporary Stage 9 repair admission (human, 2026-11-11)

**Closed 2026-12-09 (T-281).** Stage 9 is done and this provision's window
has ended; the text below is kept as the audit record, not an active
permission. The mechanism is dead at the launch boundary: admission
evidence must be Jev-sourced, so the archived runtime entry
`.agentsflower/tasks/.runtime/stage9-human-launch.py` can no longer mint a
`human-exception` admission - invoking it is refused before any worker
starts. The historical `human-exception` route events, this provision, the
decisions-log records and `docs/stage9-orchestration-handoff.md` stay
readable.

The human explicitly permits Developer and independent Tester launches on
Devin `swe-2-max` during the approved AgentsFlower repair when Jev cannot
confidently choose the effort. Record these launches as human exceptions,
with the actual contract hash; do not fabricate Jev confidence or request IDs.
The Conductor may use this exception at the routing admission boundary of the
existing launcher. Keep its worktree preparation, access/model probes,
limits, time bounds, exact-SHA independent review, gate and acceptance.
This exception is confined to Stage 9 repair contracts and ends on completion.

- Main branch: main.
- Human language: Russian.
- Team Mode is authorized; Single Mode is appropriate for a scoped maintenance task.
- Worker worktrees, when needed: `E:\Projects\AgentFlow\worktrees`.
- Automated tests may create disposable repositories/checkouts in the OS temporary directory.
- This repository's product is the AgentFlow template. Release and verification
  requirements are in [AGENTS.md](../../AGENTS.md#project-rules).
- No push or production deployment without an explicit human request.

Workflow, role ownership and communication: [protocol](ai-handoff-protocol.md).

## Current execution authorization (human, 2026-10-17)

- Execute sequentially: verify the already-closed Stage 3; complete a bounded
  Stage 4 drift review/rollout cycle; then implement Stage 5 per improvement-plan.md.
  Reconcile existing implementations rather than duplicating completed work.
- Human authorizes decomposition, task approval and Developer/Tester execution
  within that scope without another plan approval. Preserve stage ordering.
- Orchestration uses Devin swe-2-high. Prefer the same model for workers, while
  assessing task difficulty. Before assigning a required stronger model, freshly
  check concrete Gemini, Claude and GPT options in agy for inference access and
  resources. Catalog presence is not quota evidence; remaining quota unknown must
  be explicit. Respect observed limits; do not bypass a quota failure.
- Align all affected documentation with accepted behavior through scoped Developer
  tasks, including README, English/Russian guides, protocol, roles/tool notes and
  migration/release documentation. Serialize shared release metadata.
- Repository-only scope (explicit human clarification, 2026-10-17): all further
  work is restricted to AgentFlow and its own task/disposable test checkouts.
  WatermarkRemover is a separate project: no rollback of the previous update
  and no further changes, updates, commits or worker launches there.
  No modifications or rollout in any other product repository. Earlier pilot
  references are historical/deferred scope, never current authorization.
  Validate installer/migration/rollout in disposable AgentFlow fixtures;
  keep any unmet external rollout criterion explicitly out of scope.
- No tags, publication or deployment. The earlier push authorization covered
  completed v2.12.0 origin/main; it does not authorize future stage pushes.

## Mandatory assessed-adequacy routing (human, 2026-10-17)

Supersedes the default-only worker routing above. Full text:
`.agentsflower/tasks/.runtime/required-routing-policy-2026-10-17.md` (imported as
durable rules below; the runtime file stays the handover record).

- Every task (Developer/Tester/Deployer) needs a persisted Jev assessment via
  `route.py` before execution. Requirements are evaluated independently of
  availability. `.agentsflower/docs/model-options.json` is the live config
  (created 2026-10-17; TypeSafe key via AGENTFLOW_TYPESAFE_KEY_FILE, never
  printed or committed).
- swe-2-high is the project floor and preference, not permission to run tasks
  requiring more. If assessment requires stronger, swe-2-high is ineligible;
  adequate concrete Devin models are searched first (swe-2-max, gpt-6-astra-*,
  claude-opus-5-5-* families are configured), then other CLIs. Missing,
  low-confidence or failed assessment blocks the launch - no silent manual
  fallback; an explicit auditable human exception may replace it.
- At launch the resolved model/effort after env/CLI overrides must not be
  lower than the assessed selection; retries, fallbacks and backups satisfy
  the same requirement. Changed contracts invalidate the assessment.
- Observed holds stay honored: a blocked model family does not imply the whole
  tool is blocked (quota groups), and exhausted models are never bypassed.
  No numeric quota balances are persisted; catalog presence is not quota
  evidence; unknown stays unknown.
- The enforcement code is delivered by T-074/T-076/T-078 (the bounded
  replacement of T-040), each with an exact-SHA independent Tester; until it lands, admission is the Orchestrator's
  recorded route.py assessment plus this file.

## Urgent execution discipline (2026-10-18)

Implements the human's request to diagnose stalled work and restore bounded
progress; rationale and scoped routing exceptions are in state/decisions.md.

- Use the gate's actual Result syntax for every criterion:
  `- A-01: pass - <evidence>` (or partial/unverified/fail with the task's ID).
  Older role examples without the colon and explicit verdict are obsolete;
  T-036 must align those examples. Never invent evidence to satisfy the parser.
- Run the mandatory whole suite before a code commit, once after a coherent
  change. Do not repeat a green whole suite merely to change redirection,
  display format or confidence wording. Changed inputs or a diagnosed failure
  justify new checks; acceptance contracts use relevant scoped commands.
- A timeout requires inspection of preserved progress and the actual cause,
  not a blind fresh context or an unchanged retry. A same-task Devin native
  conversation may be resumed through the launcher after verified stop; never
  share it across tasks, and never leave its resume flag in global settings.
- Keep attempt/verification history and drafts. A successor changes a real
  scope or fixes a diagnosed defect; it is not a way to hide failed attempts or
  silently reset a budget. Preserve required routing and independent review.

## Devin preference and reported availability (human, 2026-10-18)

- Prefer Devin for development, independent testing and orchestration. The
  human reports no Devin usage limits until 2026-11-01 (exact cutoff time not
  supplied). This is human-reported qualitative availability, not a measured
  numeric account balance.
- Independent testing still uses a fresh session and an isolated checkout of
  the exact artifact. The human's Devin preference supersedes the generic
  preference for a different CLI; independence and evidence are not waived.
- Preserve mandatory assessed adequacy, concrete model access probes, task
  duration/attempt caps and any actual observed provider hold. Use another
  tool only when no adequate Devin option is usable; never lower requirements
  or bypass an observed quota failure because of the availability report.
- The Codex and Claude CLIs have no usable resources and do not work (human,
  2026-10-18). Every subsequent assessment must treat both as unavailable;
  they are statically excluded via `until` fields in docs/model-options.json.
  Devin-hosted model families are unaffected. Restore by removing those
  fields when the human reports resources back.

## Conductor / Chat Boundary vs Autonomous Worker Execution (human, 2026-10-24)

- The main IDE / chat session functions EXCLUSIVELY as the Conductor / Cockpit for communication, architectural discussion, task contract formalization, and human approvals.
- Modifying, writing, or hacking production/project code directly in this chat session is STRICTLY FORBIDDEN.
- All code implementation, refactoring, and bug fixes MUST be executed exclusively by autonomous AgentsFlower worker roles (`developer`, `tester`, etc.) dispatched via `.agentsflower/tools/run_task.py` or `.agentsflower/tools/dispatch.py` in isolated task worktrees.
- No task can be marked done without independent verification by the `tester` role and gate validation.

## 2026-11-25 ACP_* environment poison (recurring, always apply)

Shells spawned inside Devin Desktop / the IDE inherit `ACP_BACKEND=windsurf`, `ACP_CLIENT`, `ACP_SESSION_ID`, `ACP_TOOL_VERSION`, `ACP_AGENT`. Under that env the `devin` CLI reports "Not logged in" and `devin -p` worker/orchestrator launches die at startup even with a valid `credentials.toml`; `run_task.py` pre-flight probes break the same way. This has repeatedly been misdiagnosed as a real logout and has repeatedly stalled the fleet.

- Verify before any auth conclusion: `env -u ACP_BACKEND -u ACP_CLIENT -u ACP_SESSION_ID -u ACP_TOOL_VERSION -u ACP_AGENT devin auth status` (clean env), plus `credentials.toml` mtime. Only if clean-env status still fails may a human re-login be requested (TUI needs a live TTY, or `--force-manual-token-flow`).
- Launch nothing detached from a poisoned env - conductor.ps1, run_task.py workers and orchestrator sessions inherit `ACP_*` through the spawn call and die on auth. Strip `ACP_*` inside the launched process before spawning anything (`Get-ChildItem env: | ? Name -like 'ACP_*' | % { Remove-Item "env:$($_.Name)" }`).
- Mass-casualty signature: every `in progress` attempt dead at once + dead conductor + "Not logged in" in session logs = poisoned spawner, not an outage. Recovery used on 2026-11-25: clean-env conductor restart, then `python .agentsflower/tools/run_task.py T-NNN <tool>` relaunches (the launcher finalizes the dead attempt with a recovery record and starts the next attempt).
