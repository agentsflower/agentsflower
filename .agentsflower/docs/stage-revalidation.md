# Historical stage revalidation

Why this exists: Task Files from earlier layout eras (and earlier releases) name check
commands against paths that moved - `.agentflow/` to `.agentsflower/`, relocated tools,
renamed entry points. A stage revalidation must reproduce those checks without rewriting
the archived contracts or their past results.

## How `gate.py stage <n>` resolves a check command

For each `done` developer contract of the stage the gate reruns its `## Checks` commands.
Each command resolves in this order:

1. **Explicit reviewed equivalent.** `state/stage-check-equivalents.json` maps an
   original check command to the command that proves the same thing on the current
   layout: `{"python .agentflow/tools/...": "python .agentsflower/tools/..."}`. This is
   project memory a template update never touches; entries are written by a human review
   of the historical contract, never guessed by the gate.
2. **No layout path: run verbatim.** A command that names neither `.agentflow/` nor
   `.agentsflower/` runs as the contract wrote it.
3. **Mechanical layout rewrite.** Otherwise the gate rewrites the layout prefix to the
   installed one - and runs it only when every layout path the rewritten command names
   exists on disk. A rewrite whose target does not exist is not an equivalent.
4. **Otherwise it fails.** "Layout drift without a reviewed equivalent" names the command
   and the missing paths - a missing mapping is a failing check, never a silent skip.

The log records which form ran (`equivalent: <ran> <- <original>`), so layout drift is
separated from genuine new failures.

## Reviewing the historical contracts

The Stage 5/6 developer contracts whose check commands name the legacy layout need one
reviewed line each in `state/stage-check-equivalents.json`. For every entry record what
the original command proved and why the replacement proves the same thing today; a
command that no longer has any equivalent is itself the finding, and the stage stays
red until it is resolved.

## Stage 8 reconciliation (Orchestrator)

Reconciling Stage 8 means comparing three records, not trusting any one of them:

- the plan's stage state (`.agentsflower/docs/project-plan.md`),
- the ledger statuses (`.agentsflower/state/tasks.md`),
- the Task Files on disk and their Results.

A task is done only when the ledger says `done` *and* exact-SHA evidence binds it: the
Tester's `Verifies:` records the Developer's full `Change:` SHA, resolved through
`gate.full_shas` so a short spelling of the same commit still matches and a different
commit never does. A Tester verdict recorded against a different artifact is stale
evidence - the task stays unfinished and the scheduler asks for a fresh independent
review; it is never closed by the old pass. Unfinished stays unfinished until the
evidence meets the gate.
