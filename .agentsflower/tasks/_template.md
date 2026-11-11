# T-NNN: <short title>

<!-- Task File template. Only the Orchestrator copies and fills it: .agentsflower/tasks/T-NNN-slug.md.
     Fields, states, gates: ../docs/ai-handoff-protocol.md. Task state lives in ../state/tasks.md. -->

Role: developer | tester | deployer
Tool: claude | codex | agy | devin | antigravity      <!-- ../roles/tool-routing.md -->
Model: <model>[, effort=<level>]               <!-- optional; from docs/model-options.json or route.py; delete to use the tool's default -->
Backup Tool: claude | codex | agy | devin        <!-- optional; Jev's best eligible alternative on another CLI -->
Backup Model: <model>[, effort=<level>]        <!-- optional; selected only before the first attempt -->
Routing exception: <reason>                    <!-- optional; auditable human override of routing admission, recorded as a human decision -->
Stage: <Stage number from .agentsflower/docs/project-plan.md>
Depends on: T-xxx | none
Repo: <repo>[, <repo>...]                      <!-- workspace only: repositories from .agentsflower/workspace.json; delete the line in a single repository -->
Branch: t-NNN-slug                            <!-- developer -->
Worktree: <worktrees>\<repo>-t-NNN-slug       <!-- developer; <worktrees> from Project rules -->
Independent check: tester | none - <reason>   <!-- developer -->
Resume: none                                  <!-- after a failed attempt: <commit SHA> | start fresh -->
Verifies: T-xxx @ <SHA>                       <!-- tester: checked task and commit; workspace: T-xxx @ <repo>@<SHA>, ... -->
Deploys: <SHA>                                <!-- deployer; workspace: <repo>@<SHA>, ... -->
Target: staging | prod                        <!-- deployer; tester after a deploy. Pre-merge tester: delete the line -->

## Goal

One or two sentences: what must be different.

## Read first

- files to read

## Allowed files

<!-- Tests that check the changed behaviour belong here too: an old test that contradicts the task, left in Do not touch, guarantees `blocked`. -->

- what may change (tester, deployer: nothing)

## Do not touch

- what must not change

## Setup

<!-- Prepared by the launcher before the start, not by the worker: `- link: node_modules`, `- copy: dist`, `- env: FOO=bar`. "nothing" is an answer too. -->

## Port

<!-- Developer or tester that starts a server or tests: PORT=<unique in this batch>. Tests read it from the environment. -->

## Rebuild together

<!-- Deployer, and developers of shared parts: what is rebuilt or deployed with this task, in dependency order. "nothing" is an answer too. -->

## Acceptance criteria

<!-- Every required criterion carries a stable `X-NN:` ID. The Result maps each ID to
     `- <id>: pass | partial | unverified | fail - <evidence>`; file paths named as evidence
     must exist inside this task's Allowed files. -->

- [ ] C-01: checkable criterion 1
- [ ] C-02: checkable criterion 2

## Checks

<!-- Exact commands that prove the criteria; the worker and acceptance run them verbatim (PowerShell on Windows, sh elsewhere).
     Narrow: one spec file or filter; local only (AGENTFLOW_TARGET=local).
     A check without a command (screenshot, manual step): its own line without backticks, and give the task a Tester. -->

- `<command>` - which criterion it proves

## Result

<!-- Filled by the worker below this heading only. Format: its role file. Nothing above this heading may change, and the header never repeats this heading text. -->
