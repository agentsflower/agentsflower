# Stage 9 ownership handoff to Devin Orchestrator

Human instruction, 2026-11-11: appoint Devin as AgentsFlower Orchestrator
for work that has not started. The current chat finishes already started
work. This supersedes the earlier permission for chat-led scheduling of all
remaining repairs; the temporary Devin-max admission exception stays valid.

## Work already started

- T-212 and T-222 are done and accepted on main (2.18.1 at a9df6e9).
- T-223 timed out and is rejected; its preserved core became T-224.
- T-224 is rejected, preserving commit 7944218. It must not be accepted.
- T-225 attempt 1 is RUNNING under the current chat's control. It carries
  the preserved core plus the remaining repairs, on branch
  t-225-complete-runtime-and-distribution-repair in the corresponding
  E:/Projects/AgentFlow/worktrees directory. Do not start, stop, edit its
  contract, retry, or accept this task during the assignment-only handoff.

The old T-210, T-211, T-213 through T-221 were explicitly superseded and
cancelled, not completed. Their requirements are carried by T-225. T-226
was never launched and is cancelled because it targeted the rejected core.
No other ready Developer task should be resurrected blindly.

## Work assigned to the Devin Orchestrator

Assigned native session: `solid-aardvark`. Its assignment-only turn exited 0
and produced `.runtime/devin-stage9-assignment.json`. Resume the same session
from the repository root after the current task reaches its terminal Result.

After the chat reports T-225's actual terminal Result and explicitly releases
the next step, take ownership of ALL work that has not started: independent
Tester on its exact SHA, any required successor fixes, full integration and
Stage 9 release verification. Create and approve these task contracts under
the existing human approval. Enforce independent review and gate acceptance.

The current chat continues monitoring the already-started T-225. Coordinate
before accepting it so that there is one writer of ledger and canonical
memory. The assignment session initially acknowledges the boundary and exits;
it is resumed for the next phase when the running attempt reaches a result.

For that next phase, create and execute the NEW independent Tester yourself,
accept its Result only through the gate, then return its actual verdict and
evidence to the chat. Leave T-225 acceptance/rejection to the chat, which owns
that already-started task. Pause ledger writes while the chat closes it. Once
T-225 is closed, continue all future tasks and final validation as Orchestrator.

## Sources and constraints

- Actual role: E:/Projects/AgentFlow/code/.agentsflower/roles/orchestrator.md.
- Actual protocol: E:/Projects/AgentFlow/code/.agentsflower/docs/ai-handoff-protocol.md.
- Actual rules, handoff, ledger and Task Files are inside .agentsflower.
  Legacy .agentflow paths inside old instructions are known defects; resolve
  these references against the existing .agentsflower files, never invent a
  second installation or use a parent repository as source authority.
- Use the Devin platform. The explicit temporary user exception permits
  swe-2-max on approved Stage 9 repairs when Jev effort confidence is low.
  Keep all other launcher checks. Record human-exception provenance, never
  fabricate a Jev request or confidence.
  The chat's reviewed launch command is preserved as the git-ignored runtime
  entry `.agentsflower/tasks/.runtime/stage9-human-launch.py`. Invoke it with
  the approved task ID from the repository root when this exception is needed.
  It only supplies human admission and delegates execution to the existing
  run_task.cmd_launch, retaining its normal preflight and runtime checks.
- Never write product code as Orchestrator. Workers use isolated worktrees.
- No push, tag, publication, rollout to installed projects or deployment is
  authorized. Prepare concrete local evidence before requesting a needed
  remote action.
- scan_checks.py was traced to the earlier T-223 native session and preserved
  as `.runtime/T-223.scan_checks.py`; it is an audit helper, not product code.
