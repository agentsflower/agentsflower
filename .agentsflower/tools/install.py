"""Install AgentsFlower into a project, or update it, without touching anything outside its own files.

Run from the template checkout:

  python <template>/.agentsflower/tools/install.py <project>             # install
  python <template>/.agentsflower/tools/install.py <project> --update    # replace template-owned files with this version
  add --dry-run to print every action without writing anything
  add --inside-repo to install into a subfolder of a repository (a monorepo package) on purpose

A folder that holds several repositories (a workspace):

  python <template>/.agentsflower/tools/install.py <workspace> --workspace [--repos a,b] [--git-init]

  The workspace root becomes a small memory repository that tracks only AgentsFlower files and the root entry
  points; the product repositories stay independent and are listed in `.agentsflower/workspace.json` (found
  automatically: child folders with their own `.git`). `--git-init` runs `git init` in the workspace root when
  it is not a repository yet; without it the installer refuses and says so.

`--git-init` also works for a standalone project: when the target is not the root of a git repository of its own
yet - no work tree at all, or a subfolder of an unrelated repository - `git init -b main` creates one there.
After the files are written the installer creates the initial commit when the repository still has none
(worktrees and the verify gates need a HEAD commit). The commit contains the installed files only; unrelated
files in the folder stay on disk, uncommitted.

What it writes (protocol section "Installing or updating AgentsFlower"):
- `<project>/.agentsflower/`: the template-owned files (protocol, roles, commands, Task File template, tools,
  dashboard, tests, README, VERSION). Project-owned memory files are created only when missing and never
  overwritten; `template-source.json` records where the install came from (for `upstream.py`).
- `AGENTS.md`, `CLAUDE.md`, `.gitignore`: one block between `agentsflower:begin` / `agentsflower:end` markers;
  the rest of an existing file is left exactly as it is. A missing file is created.
- `.claude/commands/<name>.md`: one-line pointers to `.agentsflower/commands/`; an existing file with other
  content is kept and reported.

Legacy migration: `--update` on a project that holds only a legacy `.agentflow/` installation moves the whole
directory to `.agentsflower/` (project-owned state, task contracts and runtime records move with it), refreshes
the template-owned files and entry points there, and re-points managed MCP entries that the installer wrote.
The move is a same-directory rename and is recorded in the plan; a repeated update finds the canonical layout
and is a no-op.

Safety: it deletes nothing; it refuses a target that is not the root of a git work tree (the tools need git, and
a folder that merely sits inside a larger repository, such as a home folder under git, is almost always a
mistake); it refuses to install over an existing `.agentsflower/` or a legacy `.agentflow/` without --update,
and it refuses a target that holds both layouts - all before Git initialization, project registration or any
file write; --update refuses while a template-owned file it would replace has uncommitted changes. Files the
project added inside the layout directory are kept and listed.

Optional MCP client configuration (explicit `--mcp`, never implicit): merges an `agentsflower` server entry
into the client's project config - `.mcp.json` for Claude Code (`--mcp-client claude`, default) or
`.cursor/mcp.json` for Cursor (`--mcp-client cursor`; project `.mcp.json` is Claude Code's location, not
auto-discovered by Cursor). Unrelated keys and other servers are preserved byte-for-byte; a malformed file or
an `agentsflower`/`agentflow` entry the installer did not write is refused before any write, Git
initialization or project registration, so the target stays completely untouched. The entry
points at the target's own installed `.agentsflower/tools/mcp_server.py` without privileged tools or
credentials; it needs the optional `mcp` extra.
"""
import argparse
import filecmp
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

TEMPLATE_FLOW = Path(__file__).resolve().parent.parent  # <template>/.agentsflower

# template-owned paths inside the flow dir (directories are copied recursively, minus SKIP)
OWNED = ["README.md", "VERSION", "docs/ai-handoff-protocol.md", "docs/typesafe.md", "roles", "commands", "tasks/_template.md",
         "tools", "dashboard", "studio", "skills", "tests"]
OWNED_DIRS = ("roles", "commands", "tools", "dashboard", "studio", "skills", "tests")
SKIP = {"__pycache__", "out", "versions", ".runtime", "mockups"}

# project-owned files created once from a stub, never overwritten
STUBS = {
    "state/handoff.md": "# Handoff\n\nAs of: <date>, <main>@<SHA>\n\n## Goal\n\n## Verified state\n\n## Read first\n",
    "state/current-step.md": "# Current step\n\nInstall AgentsFlower: fill Project rules, then the plan (protocol, \"Installing or updating AgentsFlower\").\n",
    "state/decisions.md": "# Decisions\n",
    "state/known-issues.md": "# Known issues\n",
    "state/session-log.md": "# Session log\n",
    "state/questions.md": "# Questions for the human\n\nWritten by a background Orchestrator (protocol, \"Autonomous orchestration\"); answered entries are removed.\n",
    "state/tasks.md": (
        "# Task Ledger\n\nOne row per task. Written only by the Orchestrator (or a Single Mode session). "
        "Statuses and flow: `docs/ai-handoff-protocol.md`, section \"Task lifecycle\". How this file relates "
        "to `docs/project-plan.md` and `state/current-step.md`: section \"Planning levels\". Task files: `tasks/`.\n\n"
        "| ID | Title | Stage | Role | Tool | Status | Depends on | Commit / artifact | Notes | Updated |\n"
        "|---|---|---|---|---|---|---|---|---|---|\n"),
    "docs/project-plan.md": "# Roadmap\n\n## Stage 1: <name>\n\nState: current\n\nExit criteria:\n- <checkable criterion>\n",
    "docs/project-rules.md": (
        "# Project rules\n\nProject-owned; a template update never changes this file "
        "(protocol, Terms: Project rules).\n\n"
        "- Main branch: <main | master>.\n"
        "- `<worktrees>` = <one folder outside the repository and outside cloud sync>.\n"
        "- Talk to the human in <language>.\n\n"
        "## Preflight\n\n- deny: `\\bgit\\s+push\\b`\n- parallel: codex=1\n\n"
        "## Tool routing\n\n<installed tools, their paths and limits on this machine>\n"),
    "docs/model-options.json": (
        '{\n  "policy": "<how to choose: what is free or has unused capacity, what is limited, testers on another tool>",\n'
        '  "jev_model": "jev-1.13.0",\n'
        '  "options": {\n'
        '    "claude": {"tool": "claude", "model": "sonnet", "efforts": ["low", "medium", "high", "xhigh", "max"], "what": "complex multi-file work and architecture", "not_for": "long mechanical work"},\n'
        '    "codex": {"tool": "codex", "model": "gpt-6.1-sol", "efforts": ["low", "medium", "high", "xhigh", "max", "ultra"], "what": "long tasks, testers (sandboxed review)", "not_for": "UI design"},\n'
        '    "devin": {"tool": "devin", "model_by_effort": {"medium": "swe-2-medium", "high": "swe-2-high", "max": "swe-2-max"}, "what": "software implementation and testing", "not_for": "work that requires a different vendor model"}\n'
        '  }\n}\n'),
}

# project-owned subtrees: on a partial-migration conflict these merge file-by-file (real content
# wins) instead of the whole legacy tree losing to whatever the partial canonical holds
MERGE_PROTECTED = ("state", "tasks")

COMMANDS = ["handoff-cmd", "start-role", "start-session", "update-memory", "update-runbook"]
MCP_CONFIGS = {"claude": ".mcp.json", "cursor": ".cursor/mcp.json"}
GITIGNORE = [".agentsflower/tasks/.runtime/", ".agentsflower/dashboard/out/", ".agentsflower/dashboard/versions/", "__pycache__/"]
NOT_REPOS = {".git", ".agentsflower", ".agentflow", ".claude", "node_modules", ".worktrees"}
BEGIN, END = "<!-- agentsflower:begin -->", "<!-- agentsflower:end -->"
LEGACY_BEGIN, LEGACY_END = "<!-- agentflow:begin -->", "<!-- agentflow:end -->"
GBEGIN, GEND = "# agentsflower:begin", "# agentsflower:end"
LEGACY_GBEGIN, LEGACY_GEND = "# agentflow:begin", "# agentflow:end"


def version():
    return (TEMPLATE_FLOW / "VERSION").read_text(encoding="utf-8").strip()


def agents_block():
    return f"""{BEGIN}
## AgentsFlower

AgentsFlower version: {version()}. Workflow files live in `.agentsflower/`; this block is template-owned and replaced on update.

Workflow and instruction authority: `.agentsflower/docs/ai-handoff-protocol.md`. Start with the applicable session section below. Project settings:
`.agentsflower/docs/project-rules.md` (and any rules in this file outside this block).

- With a role (`.agentsflower/roles/<role>.md`, or `/start-role <role> ...`): protocol section "Starting a role session".
  Workers (developer, tester, deployer) do not update project memory.
- Without a role (Single Mode): protocol section "Starting a new AI session" before substantial work; "Updating memory"
  before ending a long session.
{END}"""


def claude_block():
    return f"""{BEGIN}
## AgentsFlower

@AGENTS.md

Slash commands (plain Markdown in `.agentsflower/commands/`, pointers in `.claude/commands/`): `/start-role <role> [task file]`,
`/start-session`, `/update-memory`, `/handoff-cmd`, `/update-runbook`.
{END}"""


def command_pointer(name):
    return f"Read `.agentsflower/commands/{name}.md` and follow its instructions.\nArguments: $ARGUMENTS\n"


WORKSPACE_ONLY = ["/*", "!/.agentsflower/", "!/AGENTS.md", "!/CLAUDE.md", "!/.claude/", "!/.gitignore",
                  "/.claude/settings.local.json"]


def gitignore_block(repos=()):
    """Workspace: the memory repository tracks only AgentsFlower files and the root entry points (track more with a
    `!/<path>` line outside the block) and names every product repository it holds as ignored."""
    ws = WORKSPACE_ONLY + [f"/{r}/" for r in repos] if repos else []
    return "\n".join([GBEGIN] + ws + GITIGNORE + [GEND])


def nested_repos(target: Path):
    return sorted(d.name for d in target.iterdir()
                  if d.is_dir() and d.name not in NOT_REPOS and (d / ".git").exists())


class Plan:
    def __init__(self, dry):
        self.dry, self.actions, self.notes, self.written = dry, [], [], []
        self.prior, self.new_dirs = {}, []  # rollback data: original bytes (None = absent) and created dirs

    def _record(self, path: Path):
        if path not in self.prior:
            try:
                self.prior[path] = path.read_bytes()
            except OSError:
                self.prior[path] = None  # not a readable file before this run: created by us, or a directory

    def _mkdir(self, parent: Path):
        missing, p = [], parent
        while not p.exists() and p != p.parent:
            missing.append(p)
            p = p.parent
        parent.mkdir(parents=True, exist_ok=True)
        self.new_dirs += missing

    def rollback(self):
        """Undo this plan's writes after a failed run: files it created are removed, files
        it overwrote get their pre-run content back, and directories it created are removed
        once empty - so a plain re-run starts from the pre-install state. Paths the plan
        never touched (pre-existing files, legacy-migration renames) are left alone."""
        for path, before in reversed(list(self.prior.items())):
            try:
                if before is None:
                    path.unlink(missing_ok=True)
                else:
                    path.write_bytes(before)
            except OSError:
                pass
        for d in sorted(set(self.new_dirs), key=lambda p: len(p.parts), reverse=True):
            try:
                d.rmdir()
            except OSError:
                pass

    def write(self, path: Path, text: str, what: str):
        self.actions.append(f"{what}: {path}")
        if not self.dry:
            self._mkdir(path.parent)
            self._record(path)
            path.write_text(text, encoding="utf-8", newline="\n")
            self.written.append(path)

    def copy(self, src: Path, dst: Path, what: str):
        self.actions.append(f"{what}: {dst}")
        if not self.dry:
            self._mkdir(dst.parent)
            self._record(dst)
            shutil.copy2(src, dst)
            self.written.append(dst)


def git(target, *args):
    p = subprocess.run(["git", "-C", str(target), *args], capture_output=True, text=True)
    return p.returncode, p.stdout.strip()


def owned_files():
    """(relative path inside the flow dir, source path) for every template-owned file."""
    out = []
    for rel in OWNED:
        src = TEMPLATE_FLOW / rel
        if src.is_dir():
            for f in sorted(src.rglob("*")):
                if f.is_file() and not (SKIP & set(f.relative_to(TEMPLATE_FLOW).parts)):
                    out.append((f.relative_to(TEMPLATE_FLOW).as_posix(), f))
        elif src.exists():
            out.append((rel, src))
    return out


def merge_block(existing: str | None, block: str, begin: str, end: str, new_file_head: str,
                legacy_begin: str | None = None, legacy_end: str | None = None) -> str:
    if existing is None:
        return new_file_head + block + "\n"
    if begin in existing and end in existing:
        a, rest = existing.split(begin, 1)
        _, b = rest.split(end, 1)
        return a + block + b
    if legacy_begin and legacy_end and legacy_begin in existing and legacy_end in existing:
        a, rest = existing.split(legacy_begin, 1)
        _, b = rest.split(legacy_end, 1)
        return a + block + b
    return existing.rstrip("\n") + "\n\n" + block + "\n"


def mcp_entry(target: Path, flow_name: str = ".agentsflower") -> dict:
    """The MCP client config entry: run the target's own installed server, no credentials."""
    return {"command": sys.executable,
            "args": [str(target / flow_name / "tools" / "mcp_server.py")]}


def _managed_mcp_path(target: Path, entry) -> str | None:
    """The layout directory a recognized installer-written MCP entry points at ('.agentsflower' or
    '.agentflow'), else None: an entry is managed when it is exactly one arg naming the mcp_server.py
    inside one of the two layout directories of this target."""
    if not isinstance(entry, dict):
        return None
    args = entry.get("args")
    if not (isinstance(args, list) and len(args) == 1 and isinstance(args[0], str)):
        return None
    for name in (".agentsflower", ".agentflow"):
        if str(target / name / "tools" / "mcp_server.py") == args[0]:
            return name
    return None


def _migrate_mcp_file(plan: Plan, target: Path, cfg: Path):
    """Re-point managed MCP entries from `.agentflow` to `.agentsflower` inside one client config:
    the installer repairs only entries it can prove it wrote. A foreign 'agentsflower' entry, a
    malformed file, or an unrepairable managed entry stops the migration before any write."""
    if not cfg.exists():
        return
    try:
        data = json.loads(cfg.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as e:
        raise SystemExit(f"STOP: {cfg} is not valid JSON ({e}); the migration cannot tell whether it "
                         "holds a managed AgentsFlower entry, so nothing was written. Fix or remove it.")
    if not isinstance(data, dict) or not isinstance(data.get("mcpServers", {}), dict):
        raise SystemExit(f"STOP: {cfg} must hold a JSON object with an 'mcpServers' object; refusing to change it")
    servers = data["mcpServers"]
    canonical, legacy = servers.get("agentsflower"), servers.get("agentflow")
    managed = {}
    for key, entry in (("agentsflower", canonical), ("agentflow", legacy)):
        layout = _managed_mcp_path(target, entry)
        if layout is not None:
            managed[key] = layout
    if canonical is not None and "agentsflower" not in managed:
        raise SystemExit(f"STOP: {cfg} holds an 'agentsflower' MCP server this installer did not write "
                         f"({canonical}); refusing to overwrite it")
    if not managed:
        return  # nothing this installer wrote lives here: foreign content stays untouched
    want_entry = mcp_entry(target)
    merged = dict(servers)
    merged["agentsflower"] = want_entry
    if "agentflow" in managed:
        merged.pop("agentflow", None)
    want = json.dumps({**data, "mcpServers": merged}, indent=2) + "\n"
    if cfg.read_text(encoding="utf-8-sig") != want:
        plan.write(cfg, want, f"re-point managed MCP entry to .agentsflower in {cfg.name}")


def migrate_mcp_configs(plan: Plan, target: Path):
    """Layout migration step: repair managed entries in every known client config."""
    for rel in MCP_CONFIGS.values():
        _migrate_mcp_file(plan, target, target / rel)


def _prefer_legacy(legacy: Path, canonical: Path, rel: str) -> bool:
    """A merge-protected conflict is won by the file with real content: the legacy one
    when the canonical file is still an untouched install stub, or simply the smaller one."""
    stub = STUBS.get(rel)
    if stub is not None and canonical.read_bytes() == stub.encode("utf-8"):
        return True
    return legacy.stat().st_size > canonical.stat().st_size


def _merge_protected(src_dir: Path, dst_dir: Path, rel_dir: str):
    """Merge a project-owned subtree (state/, tasks/) file-by-file: what is missing moves over,
    a real legacy file beats an untouched-stub or smaller canonical file, and the loser keeps
    the winner's old path - nothing is deleted, it lands in the leftover directory. Type
    clashes (file vs directory) stay unresolved and go to the leftover as well. A swap cut
    short mid-merge leaves a `*.loser` parking file in the legacy tree; a re-run rejoins it
    to its legacy slot instead of carrying the marker into the canonical tree."""
    for item in sorted(src_dir.iterdir()):
        base, sep, suffix = item.name.partition(".loser")
        if sep and base and item.is_file() and (not suffix or (suffix.startswith("-") and suffix[1:].isdigit())):
            # a canonical loser parked by a swap an earlier run did not finish
            slot = src_dir / base
            if not slot.exists():
                item.rename(slot)
            continue
        dst = dst_dir / item.name
        if not dst.exists():
            item.rename(dst)
        elif item.is_dir() and dst.is_dir():
            _merge_protected(item, dst, f"{rel_dir}/{item.name}")
        elif item.is_file() and dst.is_file() and _prefer_legacy(item, dst, f"{rel_dir}/{item.name}"):
            parked = src_dir / f"{item.name}.loser"
            n = 0
            while parked.exists():
                n += 1
                parked = src_dir / f"{item.name}.loser-{n}"
            dst.rename(parked)    # the canonical loser parks in the legacy tree...
            item.rename(dst)      # ...the real legacy file takes its place...
            parked.rename(item)   # ...and the loser keeps the legacy slot for the leftover dir
    try:
        src_dir.rmdir()  # fully merged: nothing left behind for the leftover directory
    except OSError:
        pass


def plan_mcp_config(plan: Plan, target: Path, client: str):
    """Merge the `agentsflower` server into the client's project MCP config, preserving
    unrelated keys and servers. Refuses malformed JSON and an entry this
    installer did not write - before anything is written."""
    cfg = target / MCP_CONFIGS[client]
    entry = mcp_entry(target)
    data = {}
    if cfg.exists():
        try:
            data = json.loads(cfg.read_text(encoding="utf-8-sig"))
        except (OSError, json.JSONDecodeError) as e:
            raise SystemExit(f"STOP: {cfg} is not valid JSON ({e}); fix or remove it, then run --mcp again")
        if not isinstance(data, dict) or not isinstance(data.get("mcpServers", {}), dict):
            raise SystemExit(f"STOP: {cfg} must hold a JSON object with an 'mcpServers' object; refusing to change it")
        servers = data.get("mcpServers") or {}
        for key in ("agentsflower", "agentflow"):
            existing = servers.get(key)
            if existing is None:
                continue
            layout = _managed_mcp_path(target, existing)
            if layout is not None and layout != ".agentsflower":
                continue  # managed legacy entry: re-pointed below, never refused
            if existing != entry:
                raise SystemExit(f"STOP: {cfg} holds a '{key}' MCP server this installer did not write "
                                 f"({existing}); refusing to overwrite it")
    merged_servers = dict(data.get("mcpServers", {}))
    if "agentflow" in merged_servers and _managed_mcp_path(target, merged_servers["agentflow"]) is not None:
        merged_servers.pop("agentflow")
    merged = {**data, "mcpServers": {**merged_servers, "agentsflower": entry}}
    want = json.dumps(merged, indent=2) + "\n"
    if not cfg.exists() or cfg.read_text(encoding="utf-8-sig") != want:
        plan.write(cfg, want, f"merge AgentsFlower MCP server into {client} config")


def install(target: Path, update: bool, dry: bool, inside_repo: bool = False,
            workspace: bool = False, repos=None, git_init: bool = False,
            mcp: bool = False, mcp_client: str = "claude") -> Plan:
    plan = Plan(dry)
    target = target.resolve()
    if not target.is_dir():
        raise SystemExit(f"STOP: {target} is not a folder")
    if target == TEMPLATE_FLOW.parent:
        raise SystemExit("STOP: the target is the template itself")
    canonical = (target / ".agentsflower" / "docs" / "ai-handoff-protocol.md").exists()
    legacy = (target / ".agentflow" / "docs" / "ai-handoff-protocol.md").exists()
    if canonical and legacy:
        raise SystemExit(f"STOP: {target} holds both .agentsflower/ and .agentflow/ installations; the "
                         "installer cannot tell which layout is authoritative, so it changed nothing. Remove "
                         "one directory (or finish the migration by hand), then run again.")
    if legacy and not update:
        raise SystemExit(f"STOP: {target / '.agentflow'} already holds an AgentFlow installation; run again "
                         "with --update")
    ws_file = target / ".agentsflower" / "workspace.json"
    if not ws_file.exists() and (target / ".agentflow" / "workspace.json").exists():
        ws_file = target / ".agentflow" / "workspace.json"
    if update and ws_file.exists():
        workspace = True
        repos = repos or json.loads(ws_file.read_text(encoding="utf-8-sig")).get("repos", [])
    if workspace:
        repos = [r.strip().strip("/\\") for r in (repos or nested_repos(target)) if r.strip()]
        if not repos:
            raise SystemExit(f"STOP: no repositories found in {target} (child folders with .git); pass --repos a,b")
        missing = [r for r in repos if not (target / r / ".git").exists()]
        if missing:
            raise SystemExit(f"STOP: not git repositories: {', '.join(missing)}")
    if mcp:
        if mcp_client not in MCP_CONFIGS:
            raise SystemExit(f"STOP: unknown MCP client '{mcp_client}' (one of: {', '.join(MCP_CONFIGS)})")
        # fail before any write, git init or registration when the client config cannot
        # be merged; the merge itself still runs in plan order below
        plan_mcp_config(Plan(dry=True), target, mcp_client)
    code, top = git(target, "rev-parse", "--show-toplevel")
    if workspace and (code or Path(top).resolve() != target):
        if not git_init:
            raise SystemExit(f"STOP: the workspace root {target} is not a git repository of its own. AgentsFlower keeps the "
                             "workspace memory in a small repository there that tracks only AgentsFlower files; run again "
                             "with --git-init to create it (the product repositories stay untouched).")
        plan.actions.append(f"git init (memory repository): {target}")
        if not dry:
            subprocess.run(["git", "init", "-q", "-b", "main", str(target)], check=True)
        code, top = 0, str(target)
    elif git_init and (code or Path(top).resolve() != target):
        plan.actions.append(f"git init: {target}")
        if not dry:
            subprocess.run(["git", "init", "-q", "-b", "main", str(target)], check=True)
        code, top = 0, str(target)
    if code and dry and git_init:
        code, top = 0, str(target)
    if code:
        nested = nested_repos(target)
        raise SystemExit(f"STOP: {target} is not a git work tree. AgentsFlower tools need git (branches, worktrees, "
                          "verify). Install into the root of a git repository"
                          + (f"; this folder holds repositories ({', '.join(nested)}): install it as a workspace with "
                             "--workspace --git-init" if nested else "") + ".")
    if Path(top).resolve() != target:
        if not inside_repo:
            nested = nested_repos(target)
            raise SystemExit(f"STOP: {target} is not the root of its git repository ({top}). Install into the "
                             "repository root, or pass --inside-repo if this subfolder is meant to hold AgentsFlower"
                             + (f"; this folder holds repositories ({', '.join(nested)}): install it as a workspace "
                                "with --workspace --git-init" if nested else "") + ".")
        plan.notes.append(f"note: {target} is inside the repository {top}; .agentsflower/ will be created here, "
                          "and git commands run against that repository")
    if (target / "tools" / "gate.py").exists() and (target / "docs" / "ai-handoff-protocol.md").exists():
        raise SystemExit("STOP: an AgentsFlower 2.1 root layout (tools/, docs/ at the project root) is installed. "
                         "Move it into .agentsflower/ first (GUIDE.md, \"Migration from the root layout\").")

    canonical_flow = target / ".agentsflower"
    legacy_flow = target / ".agentflow"
    # a .agentflow directory next to an existing .agentsflower is the remnant of an
    # interrupted migration (docs/ already moved over), not a second installation -
    # resume the merge so the re-run converges instead of orphaning its items. With
    # docs/ in both layouts the run was already refused above as ambiguous.
    migrating = (update and legacy_flow.is_dir()
                 and (legacy or canonical_flow.exists()))
    source_flow = legacy_flow if migrating else canonical_flow
    installed = canonical or legacy
    if installed and not update:
        raise SystemExit(f"STOP: {source_flow} already holds AgentsFlower; run again with --update")
    if update and not installed:
        raise SystemExit(f"STOP: {canonical_flow} has no AgentsFlower to update; run without --update")

    files = owned_files()
    if update:
        changed = []
        # resuming an interrupted merge (.agentflow already lost docs/): its git status
        # is the previous run's own churn, so the check looks at the canonical side and
        # ignores what the migration itself produced there - moved-in files are
        # untracked, and merge-protected winners may have replaced tracked files.
        resuming = migrating and not legacy
        check_flow = canonical_flow if resuming else source_flow
        for rel, _ in files:
            p = f"{check_flow.name}/{rel}"
            if (check_flow / rel).exists():
                _, st = git(target, "status", "--porcelain", "--", p)
                if st and not (resuming and (st.startswith("??")
                                             or rel.split("/", 1)[0] in MERGE_PROTECTED)):
                    changed.append(p)
        if changed:
            raise SystemExit("STOP: template-owned files have uncommitted changes; commit or move them to Project "
                             "rules first:\n  " + "\n  ".join(changed))
        if migrating:
            # fail before any write when a client config cannot be migrated
            check = Plan(dry=True)
            migrate_mcp_configs(check, target)
        tpl = {rel for rel, _ in files}
        for d in OWNED_DIRS:
            for f in sorted((source_flow / d).rglob("*")) if (source_flow / d).exists() else []:
                rel = f.relative_to(source_flow).as_posix()
                if f.is_file() and rel not in tpl and not (SKIP & set(f.relative_to(source_flow).parts)):
                    plan.notes.append(f"kept (project-added, not in the template): .agentsflower/{rel}")

    flow = canonical_flow
    try:
        if migrating:
            plan.actions.append(f"migrate: {legacy_flow} -> {canonical_flow}")
            if not dry:
                if not canonical_flow.exists():
                    legacy_flow.rename(canonical_flow)  # same-directory rename: atomic, state and tasks move along
                else:
                    # interrupted earlier migration left a partial .agentsflower: move what is missing,
                    # keep canonical content on conflicts, preserve leftovers instead of deleting them.
                    # state/ and tasks/ hold project-owned data, so they merge file-by-file: a fresh
                    # stub must not silently win over real ledger rows and Task Files.
                    for item in sorted(legacy_flow.iterdir()):
                        dst = canonical_flow / item.name
                        if not dst.exists():
                            item.rename(dst)
                        elif item.name in MERGE_PROTECTED and item.is_dir() and dst.is_dir():
                            _merge_protected(item, dst, item.name)
                    try:
                        legacy_flow.rmdir()
                    except OSError:
                        if not any(legacy_flow.iterdir()):
                            raise  # emptied by the merge: nothing to keep as a leftover -
                                   # let the removal failure abort, a re-run removes it cleanly
                        leftover = target / ".agentflow-migrated-leftover"
                        n = 0
                        while leftover.exists():
                            n += 1
                            leftover = target / f".agentflow-migrated-leftover-{n}"
                        legacy_flow.rename(leftover)
                        plan.notes.append(f"note: unmigrated leftover kept at {leftover.name}/ (canonical files won)")
            migrate_mcp_configs(plan, target)

        for rel, src in files:
            dst = flow / rel
            if dst.exists() and filecmp.cmp(src, dst, shallow=False):
                continue
            plan.copy(src, dst, "update" if dst.exists() else "add")

        for rel, text in STUBS.items():
            dst = flow / rel
            if not dst.exists():
                plan.write(dst, text, "create (project-owned stub)")

        # where this install came from: project-owned, refreshed only when the source or version changes
        src_file = flow / "template-source.json"
        want = {"template": str(TEMPLATE_FLOW.parent.resolve()), "version": version()}
        have = {}
        if src_file.exists():
            try:
                have = json.loads(src_file.read_text(encoding="utf-8-sig"))
            except (OSError, json.JSONDecodeError):
                pass
        if have.get("template") != want["template"] or have.get("version") != want["version"]:
            at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            plan.write(src_file, json.dumps({**want, "at": at}, indent=2) + "\n", "record template source")

        if workspace:
            if not ws_file.exists():
                plan.write(ws_file, json.dumps({"repos": repos}, indent=2) + "\n", "create (project-owned workspace list)")
            for r in repos:
                if not dry and (target / ".git").exists():
                    _, staged = git(target, "ls-files", "-s", "--", r)
                    if staged.startswith("160000"):
                        plan.notes.append(f"note: the memory repository tracks {r} as a submodule link; untrack it with "
                                          f"`git rm --cached {r}` (the repository itself is not touched)")

        for name, block, head in (("AGENTS.md", agents_block(), "# Agent instructions\n\n"),
                                  ("CLAUDE.md", claude_block(), "# Claude instructions\n\n")):
            p = target / name
            old = p.read_text(encoding="utf-8") if p.exists() else None
            new = merge_block(old, block, BEGIN, END, head, LEGACY_BEGIN, LEGACY_END)
            if new != old:
                plan.write(p, new, "create" if old is None else "add/replace AgentsFlower block in")

        gi = target / ".gitignore"
        old = gi.read_text(encoding="utf-8") if gi.exists() else None
        new = merge_block(old, gitignore_block(repos if workspace else ()), GBEGIN, GEND, "", LEGACY_GBEGIN, LEGACY_GEND)
        if new != old:
            plan.write(gi, new, "create" if old is None else "add/replace AgentsFlower block in")

        for name in COMMANDS:
            p = target / ".claude" / "commands" / f"{name}.md"
            want = command_pointer(name)
            if not p.exists():
                plan.write(p, want, "create")
            elif p.read_text(encoding="utf-8") != want:
                text = p.read_text(encoding="utf-8")
                if "ai-handoff-protocol.md" in text or ".agentsflower/commands/" in text or ".agentflow/commands/" in text:
                    plan.write(p, want, "replace AgentsFlower pointer")
                else:
                    plan.notes.append(f"kept (not an AgentsFlower file): {p}")

        if mcp:
            if mcp_client not in MCP_CONFIGS:
                raise SystemExit(f"STOP: unknown MCP client '{mcp_client}' (one of: {', '.join(MCP_CONFIGS)})")
            plan_mcp_config(plan, target, mcp_client)

        head_rc, _ = git(target, "rev-parse", "--verify", "HEAD")
        if head_rc:
            plan.actions.append(f"git commit (initial AgentsFlower commit): {target}")
            if not dry:
                # commit the installed files only; unrelated files stay on disk, uncommitted. The commit
                # tree is built in a throwaway index so files the user staged before the install keep
                # their staged state instead of being swept into the initial commit.
                rels = sorted({p.resolve().relative_to(target).as_posix() for p in plan.written})
                if rels:
                    subprocess.run(["git", "-C", str(target), "add", "-f", "--", *rels], check=True)
                ident = []
                for key, val in (("user.name", "AgentsFlower"), ("user.email", "agentsflower@localhost")):
                    if not git(target, "config", key)[1]:
                        ident += ["-c", f"{key}={val}"]
                fd, tmp_index = tempfile.mkstemp(prefix="agentsflower-index-")
                os.close(fd)
                os.unlink(tmp_index)  # git recreates it on the first add; a missing file means an empty index
                env = {**os.environ, "GIT_INDEX_FILE": tmp_index}
                try:
                    if rels:
                        subprocess.run(["git", "-C", str(target), "add", "-f", "--", *rels],
                                       check=True, env=env)
                    tree = subprocess.run(["git", "-C", str(target), "write-tree"], check=True, env=env,
                                          capture_output=True, text=True).stdout.strip()
                    sha = subprocess.run(["git", "-C", str(target), *ident, "commit-tree", tree, "-m",
                                          "chore: initialize AgentsFlower"], check=True,
                                         capture_output=True, text=True).stdout.strip()
                    subprocess.run(["git", "-C", str(target), "update-ref", "HEAD", sha], check=True)
                finally:
                    Path(tmp_index).unlink(missing_ok=True)
        if not dry:   # so upstream.py finds this install even before its first launch
            try:
                import machine_capacity
                machine_capacity.register_project(target)
            except Exception:
                pass
    except BaseException:
        # a failed run leaves no half-installed state: undo only what this run wrote
        # (pre-existing files get their content back, they are never deleted), so a
        # plain re-run starts from the pre-install state instead of tripping over
        # leftovers like a partial ai-handoff-protocol.md that reads as installed
        plan.rollback()
        raise
    return plan


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("target", type=Path)
    ap.add_argument("--update", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--inside-repo", action="store_true")
    ap.add_argument("--workspace", action="store_true", help="the target holds several git repositories")
    ap.add_argument("--repos", help="workspace repositories, comma-separated (default: child folders with .git)")
    ap.add_argument("--git-init", action="store_true",
                    help="git init the target when it is not a repository yet (workspace: the memory repository)")
    ap.add_argument("--mcp", action="store_true",
                    help="merge the AgentsFlower MCP server into the client's project config (opt-in)")
    ap.add_argument("--mcp-client", choices=sorted(MCP_CONFIGS), default="claude",
                    help="which client config --mcp edits: claude -> .mcp.json, cursor -> .cursor/mcp.json "
                         "(default: claude)")
    a = ap.parse_args()
    plan = install(a.target, a.update, a.dry_run, a.inside_repo, a.workspace,
                   a.repos.split(",") if a.repos else None, a.git_init, a.mcp, a.mcp_client)
    head = "Would do" if a.dry_run else "Done"
    print(f"AgentsFlower {version()} -> {a.target.resolve()}{' (dry run, nothing written)' if a.dry_run else ''}")
    print(f"{head}: {len(plan.actions)} action(s)")
    for x in plan.actions:
        print("  " + x)
    for n in plan.notes:
        print("  " + n)
    if not a.dry_run and plan.actions:
        print("Next: review `git status`, fill .agentsflower/docs/project-rules.md and the plan, then commit "
              "(protocol, \"Installing or updating AgentsFlower\").")


if __name__ == "__main__":
    main()
