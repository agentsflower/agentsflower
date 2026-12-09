#!/usr/bin/env python3
"""Task gates: Task File parsing, launch preflight, acceptance verify, Stage check.

  python .agentsflower/tools/gate.py verify T-007      acceptance evidence for one task; appends to .agentsflower/tasks/.runtime/T-007.verify.json
  python .agentsflower/tools/gate.py done T-007        the completion gate: 'done' per the protocol, structured pass/fail (--out json)
  python .agentsflower/tools/gate.py stage 2           every Stage 2 task done and its Checks pass on the main branch

Used by .agentsflower/tools/run-task.ps1 (pure logic here, side effects there):
  python .agentsflower/tools/gate.py task T-007 --out f.json
  python .agentsflower/tools/gate.py preflight T-007 [--manual] [--live T-1,T-2] [--tool codex] --out f.json
  python .agentsflower/tools/gate.py endcheck T-007 --out f.json

Rules: .agentsflower/docs/ai-handoff-protocol.md. Exit code: 0 pass, 1 fail, 2 gate error.
The same commands run under a legacy .agentflow/ layout: every path above follows the installed layout directory.

Single repository: the repository holding .agentsflower/ is the product repository. Workspace:
.agentsflower/workspace.json lists product repositories (folders under the workspace root, which is a small
memory repository); a Task File names its repositories in `Repo:`, and commits are written `<repo>@<sha>, ...`.
"""
import argparse
import contextlib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledger  # noqa: E402
import quota_groups  # noqa: E402
from paths import FLOW_ROOT, REPO_ROOT, WORKSPACE_FILE  # noqa: E402

ROOT = REPO_ROOT
FLOW_NAME = FLOW_ROOT.name  # ".agentsflower" or ".agentflow": the layout this install actually uses
TASKS = FLOW_ROOT / "tasks"
RUNTIME = TASKS / ".runtime"
SHA = r"[0-9a-fA-F]{7,40}"
VERDICTS = ["pass", "partial", "unverified", "fail"]  # worst last


class TaskError(Exception):
    pass


# --- Task File parsing. HTML comments (template hints) are not content.
def section(text, name):
    m = re.search(rf"(?ms)^## {re.escape(name)}[ \t]*\r?\n(.*?)(?=^## |\Z)", text)
    return re.sub(r"(?s)<!--.*?-->", "", m.group(1)) if m else ""


def field(text, name):
    m = re.search(rf"(?m)^{re.escape(name)}[ \t]*:[ \t]*(.+?)[ \t]*(<!--.*)?$", text)
    return m.group(1).strip() if m else None


def header(text):  # everything above "## Result": the worker must not change it
    return ledger.header(text)


def sha256(s):
    return ledger.sha256(s)


# Header lines a routing decision or a retry legitimately rewrites: Tool/Model/Backup come FROM a route
# assessment and a human's Routing exception line; Resume changes per attempt. None of them may
# invalidate a recorded assessment - everything else in the header (goal, criteria, checks, setup)
# does.
ROUTING_FIELDS = ("Tool", "Model", "Backup Tool", "Backup Model", "Routing exception", "Resume")


def requirements_hash(text):
    """The fingerprint a routing assessment is bound to: the header with the ROUTING_FIELDS lines
    removed. An assessment recorded against another hash is stale and admits no launch."""
    head = header(text).replace("\r\n", "\n")
    rx = r"(?m)^(?:" + "|".join(re.escape(f) for f in ROUTING_FIELDS) + r")[ \t]*:[^\n]*(?:\n|$)"
    return sha256(re.sub(rx, "", head))


def bullets(body):
    return [m.group(1) for m in re.finditer(r"(?m)^[ \t]*-[ \t]+(.+?)[ \t]*$", body)]


def paths(body):  # tokens of each bullet that look like paths: "- `src/a.ts` - why" or "- A.md, B.md"
    out = []
    for b in bullets(body):
        for part in re.split(r",\s*", b):
            part = part.strip()
            if not part:
                continue
            m = re.match(r"^`([^`]+)`", part)
            tok = (m.group(1) if m else part.split()[0]).rstrip(".,;:")
            if re.search(r"[\\/.*]", tok):
                out.append(re.sub(r"^\./", "", tok.replace("\\", "/")).rstrip("/").lower())
            if not m and " " in part:
                break
    return out


def commands(body):
    return [m.group(1) for b in bullets(body) if (m := re.search(r"`([^`]+)`", b))]


CRIT = r"[A-Z]+-\d+"  # a required criterion's stable ID, the "- [ ] X-NN: ..." contract form


def criteria_ids(bullet_list):
    """Stable IDs of the required criteria -> (ids in order, bullets without an ID)."""
    ids, plain = [], []
    for b in bullet_list:
        m = re.match(rf"^(?:\[\s*[xX ]?\s*\]\s*)?({CRIT})\s*:", b)
        (ids.append(m.group(1)) if m else plain.append(b))
    return ids, plain


def outcome_lines(result):
    """Result outcome lines '- <id>: <verdict> - <evidence>' -> {ID: (verdict, evidence text)}."""
    out = {}
    for m in re.finditer(rf"(?m)^\s*-\s*(?:\[\s*[xX ]?\s*\]\s*)?({CRIT})\s*:\s*"
                         rf"(pass|partial|unverified|fail)\b[ \t]*(?:-[ \t]*(.*?))?[ \t]*$", result):
        out[m.group(1)] = (m.group(2), (m.group(3) or "").strip())
    return out


def glob_match(pattern, path):  # * and ** both match across '/': conservative
    if not re.search(r"[*?]", pattern):
        return False
    rx = "^" + re.sub(r"(\\\*)+", ".*", re.escape(pattern)).replace(r"\?", ".") + "(/.*)?$"
    return re.match(rx, path) is not None


def overlap(a, b):  # same file, one folder contains the other, or a glob matches
    return a == b or a.startswith(b + "/") or b.startswith(a + "/") or glob_match(a, b) or glob_match(b, a)


def task_file(tid):
    hits = sorted(TASKS.glob(f"{tid}-*.md"))
    if not hits:
        raise TaskError(f"Task File {FLOW_NAME}/tasks/{tid}-*.md not found")
    return hits[0]


def git(*args, cwd=ROOT):
    r = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, encoding="utf-8")
    return r.stdout.strip() if r.returncode == 0 else None


def git_ok(*args, cwd=ROOT):
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True).returncode == 0


def main_branch(repo=""):
    return git("rev-parse", "--abbrev-ref", "HEAD", cwd=repo_dir(repo)) or "main"


# --- repositories: "" is the single repository at ROOT; in a workspace each key is a folder under ROOT
def workspace_repos():
    if not WORKSPACE_FILE.exists():
        return []
    data = json.loads(WORKSPACE_FILE.read_text(encoding="utf-8-sig"))
    return [r.replace("\\", "/").strip("/") for r in data.get("repos", [])]


def repo_dir(repo):
    return ROOT / repo if repo else ROOT


def task_repos(head, role, checked_repos=None):
    ws = workspace_repos()
    raw = field(head, "Repo")
    if not ws:
        if raw:
            raise TaskError(f"Repo: is for a workspace; this project has no {FLOW_NAME}/workspace.json")
        return [""]
    if not raw:
        if checked_repos:  # a tester inherits the repositories of the task it checks
            return checked_repos
        if role == "deployer":
            return []
        raise TaskError(f"Repo: is required in a workspace (one or more of: {', '.join(ws)})")
    repos = [r.strip().replace("\\", "/").strip("/") for r in raw.split(",") if r.strip()]
    unknown = [r for r in repos if r not in ws]
    if unknown:
        raise TaskError(f"Repo {', '.join(unknown)} is not in {FLOW_NAME}/workspace.json ({', '.join(ws)})")
    return repos


def parse_shas(value, repos):
    """`<sha>` (one repository) or `<repo>@<sha>, ...` -> {repo: sha}; None when it does not name every repository."""
    value = (value or "").strip()
    if m := re.match(rf"^({SHA})\b", value):
        return {repos[0]: m.group(1).lower()} if len(repos) == 1 else None
    pairs = dict((k.strip().replace("\\", "/").strip("/"), v.lower())
                 for k, v in re.findall(rf"([^\s,@]+)\s*@\s*({SHA})", value))
    return pairs if pairs and sorted(pairs) == sorted(repos) else None


def sha_text(shas, short=False):
    """{repo: sha} -> the form the ledger, Verifies and records use."""
    cut = (lambda v: v[:7]) if short else (lambda v: v)
    if list(shas) == [""]:
        return cut(shas[""])
    return ", ".join(f"{k}@{cut(v)}" for k, v in sorted(shas.items()))


def sub_path(base, repo):
    return str(Path(base) / repo) if repo else str(base)


def parse_model(value):
    """`Model: <model>[, effort=<level>]` -> (model, effort); either may be None."""
    if not value or "<" in value:  # empty, or the template placeholder left in place: the tool's default model
        return None, None
    parts = [x.strip() for x in value.split(",") if x.strip()]
    model = next((x for x in parts if "=" not in x), None)
    effort = next((x.split("=", 1)[1].strip() for x in parts if x.replace(" ", "").startswith("effort=")), None)
    return model, effort


def checkouts(t):
    """What run-task.ps1 creates per repository: developer worktrees on Branch, tester detached checkouts."""
    if t["role"] == "developer":
        return [{"repo": str(repo_dir(r)), "path": sub_path(t["worktree"], r), "branch": t["branch"]} for r in t["repos"]]
    if t["role"] == "tester":
        return [{"repo": str(repo_dir(r)), "path": sub_path(t["workdir"], r), "sha": t["shas"][r]} for r in t["repos"]]
    return []


def parse(tid):
    """Fields of one Task File. Raises TaskError when a role-required field is missing or malformed."""
    f = task_file(tid)
    text = f.read_text(encoding="utf-8-sig")
    head = header(text)  # fields come from the header only: a worker report may contain "Target:" etc.
    t = {"id": tid, "file": str(f), "rel": f.relative_to(ROOT).as_posix(), "role": field(head, "Role"),
         "branch": field(head, "Branch"), "worktree": field(head, "Worktree"),
         "depends": re.findall(r"T-\d+", field(head, "Depends on") or ""),
         "allowed": paths(section(text, "Allowed files")), "denied": paths(section(text, "Do not touch")),
         "rebuild": [w for b in bullets(section(text, "Rebuild together"))
                     if re.search(r"[a-z0-9]", w := b.replace("`", "").split()[0].lower()) and w != "nothing"],
         "checks": commands(section(text, "Checks")), "acceptance": bullets(section(text, "Acceptance criteria")),
         "independent": field(head, "Independent check"), "target": "local", "env": {}, "setup": [],
         "headerHash": sha256(header(text)), "requirementsHash": requirements_hash(text),
         "routingException": field(head, "Routing exception"), "result": section(text, "Result")}
    t["criteria"] = criteria_ids(t["acceptance"])[0]
    # absolute paths: a workspace worker launches inside a product repository, where no relative
    # layout path resolves; a single-repository worker reads the same files either way.
    t["prompt"] = (f"Your role: {FLOW_ROOT / 'roles' / (str(t['role']) + '.md')}. Your task: {f}. "
                   f"Follow {FLOW_ROOT / 'docs' / 'ai-handoff-protocol.md'}, section 'Starting a role session'. "
                   f"Write your Result into exactly this file ({f}), not into a copy inside your worktree, and do not commit it.")
    setup = section(text, "Setup") + "\n" + section(text, "Port")
    for m in re.finditer(r"(?m)^[ \t]*-[ \t]*(link|copy|env)[ \t]*:[ \t]*(.+?)[ \t]*$", setup):
        if m.group(1) == "env":
            k, _, v = m.group(2).partition("=")
            t["env"][k.strip()] = v.strip()
        else:
            t["setup"].append({"kind": m.group(1), "path": m.group(2)})
    if m := re.search(r"(?m)^[ \t]*PORT[ \t]*=[ \t]*(\d+)", setup):
        t["env"]["PORT"] = m.group(1)

    role = t["role"]
    t["tool"] = field(head, "Tool")
    rv = (field(head, "Resume") or "").strip()
    t["resume"] = None if not rv or rv.lower() == "none" else rv
    t["model"], t["effort"] = parse_model(field(head, "Model"))
    t["quotaGroup"] = quota_groups.group_for(t["tool"], t["model"])
    if role in ("tester", "deployer") and (tg := field(head, "Target")):
        if tg not in ("staging", "prod"):
            raise TaskError(f"Target '{tg}': expected staging or prod")
        t["target"] = tg
    if role == "developer":
        t["repos"] = task_repos(head, role)
        t["workdir"] = t["worktree"]
    elif role == "tester":
        m = re.match(r"^(T-\d+)\s*@\s*(.+)$", field(head, "Verifies") or "")
        if not m:
            raise TaskError('tester task needs "Verifies: T-xxx @ <SHA>" (workspace: "T-xxx @ <repo>@<SHA>, ...")')
        cf = task_file(m.group(1))
        ct = cf.read_text(encoding="utf-8-sig")
        ch = header(ct)
        t["checked"] = {"id": m.group(1), "file": str(cf), "branch": field(ch, "Branch"),
                        "worktree": field(ch, "Worktree"), "result": section(ct, "Result"),
                        "allowed": paths(section(ct, "Allowed files"))}
        if not t["checked"]["worktree"]:
            raise TaskError(f"checked task {cf.name} has no Worktree")
        t["checked"]["repos"] = task_repos(ch, "developer")
        t["repos"] = task_repos(head, role, t["checked"]["repos"])
        t["shas"] = parse_shas(m.group(2), t["repos"])
        if not t["shas"]:
            raise TaskError(f"Verifies must name one commit per repository: {', '.join(r or '<SHA>' for r in t['repos'])}")
        t["sha"] = sha_text(t["shas"])
        t["workdir"] = f"{t['checked']['worktree']}.{tid.lower()}"  # disposable checkout of the checked commit
    elif role == "deployer":
        t["repos"] = task_repos(head, role) or workspace_repos() or [""]
        shas = parse_shas(field(head, "Deploys"), t["repos"])
        if not shas:  # a workspace deployer may deploy a subset: take the repositories it names
            pairs = re.findall(rf"([^\s,@]+)\s*@\s*({SHA})", field(head, "Deploys") or "")
            shas = {k: v.lower() for k, v in pairs} if pairs else None
        if not shas:
            raise TaskError('deployer task needs "Deploys: <SHA>" (workspace: "<repo>@<SHA>, ...")')
        t["repos"], t["shas"], t["sha"] = sorted(shas), shas, sha_text(shas)
        if t["target"] == "local":
            raise TaskError('deployer task needs "Target: staging | prod"')
        t["workdir"] = str(ROOT)
    else:
        raise TaskError(f"Role '{role}': expected developer, tester or deployer")
    t["checkouts"] = checkouts(t)
    return t


def baseline(t):
    """What the worker must not change during an attempt (protocol: Review isolation)."""
    b = {"taskHash": t["headerHash"]}
    if t["role"] == "tester":
        c = t["checked"]
        refs, trees = [], []
        for r in c["repos"]:
            refs.append(git("rev-parse", "--verify", "--quiet", f"{c['branch']}^{{commit}}", cwd=repo_dir(r)) if c["branch"] else None)
            wt = Path(sub_path(c["worktree"], r))
            trees.append((git("rev-parse", "HEAD", cwd=wt) or "") + (git("status", "--porcelain", cwd=wt) or "") if wt.exists() else None)
        b["checkedRef"] = refs[0] if len(refs) == 1 else json.dumps(refs)
        b["checkedTree"] = (sha256(trees[0]) if trees[0] is not None else None) if len(trees) == 1 else sha256(json.dumps(trees))
        b["checkedFileHash"] = sha256(Path(c["file"]).read_text(encoding="utf-8-sig"))
    return b


def result_field(t, name):
    return field(t["result"], name)


def ledger_rows():
    path = ledger.ledger_path()
    if not path.exists():
        return {}
    _, cols, rows, _, _ = ledger.load(path)
    return {r[0]: dict(zip(cols, r)) for r in rows}


def runtime(tid):
    """The task's attempt history, or None. Malformed state is a gate error, never 'no attempt'."""
    p = RUNTIME / f"{tid}.json"
    if not p.exists():
        return None
    try:
        return ledger.check_runtime(json.loads(p.read_text(encoding="utf-8-sig")), tid)
    except (OSError, ValueError) as e:
        raise TaskError(f"cannot read runtime state {p.name}: {e}")


def write_atomic(path, obj):
    """Runtime JSON: temp file + os.replace, so a crash mid-write never leaves a truncated record."""
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def last_attempt(tid):
    rt = runtime(tid)
    return rt["attempts"][-1] if rt and rt.get("attempts") else None


# --- preflight: all problems at once, before anything is created (protocol: Launching workers, rule 9)
def graft_blast_radius(t):
    """Files graft's blast radius reports for a task's allowed paths; [] whenever graft is missing,
    unbuilt or erroring - a launch gate degrades to the literal overlap check, never installs or waits."""
    try:
        import graft
        if not graft.resolve_graft(auto_install=False)[0]:
            return []  # resolving with auto_install would run `npm i -g` inside preflight
        rt = RUNTIME / "graft"
        had_rt = rt.exists()
        try:
            return graft.graft_blast_radius(ROOT, t.get("allowed", []))
        finally:
            if not had_rt:  # the probe created the cache dir; undo it (same cleanup as studio.py)
                shutil.rmtree(rt, ignore_errors=True)
    except Exception:
        return []


def preflight(tid, manual, live, tool=None):
    bad = []
    try:
        t = parse(tid)
    except TaskError as e:
        return None, [str(e)]
    if tool and tool != t["tool"]:   # the launch tool decides which quota group the session consumes
        t["quotaGroup"] = quota_groups.group_for(tool, t["model"])
    tpl = (TASKS / "_template.md").read_text(encoding="utf-8-sig")
    led = ledger_rows()
    status = {k: v.get("Status", "") for k, v in led.items()}
    role, pre_merge = t["role"], t["role"] == "tester" and t["target"] == "local"

    if (led.get(tid, {}).get("Notes") or "").startswith("awaiting approval"):
        bad.append(f"{tid} awaits the human's approval of the plan: python {FLOW_NAME}/tools/ledger.py approve {tid} once approved")
    if status.get(tid) not in ("ready", "in progress", "review", "blocked"):
        bad.append(f"{tid}: missing or final ledger status; cannot launch")
    if not manual and role == "deployer":
        bad.append("a Deployer runs only in the session the human designated: use -Manual")
    if not manual and role == "tester" and t["target"] == "prod":
        bad.append("a live Tester on prod runs only in the session the human designated: use -Manual")
    if role == "developer":
        if not t["branch"] or not t["worktree"]:
            bad.append("developer task needs Branch and Worktree")
        elif not t["branch"].startswith(tid.lower() + "-"):
            bad.append(f"Branch '{t['branch']}' is not named after the task ({tid.lower()}-slug)")
        if not re.match(r"^(tester|none\b.*\S.*)$", t["independent"] or ""):
            bad.append('developer task needs "Independent check: tester | none - <reason>"')
    for s, own in (("Acceptance criteria", t["acceptance"]), ("Checks", bullets(section(Path(t["file"]).read_text(encoding="utf-8-sig"), "Checks")))):
        if not [b for b in own if b not in bullets(section(tpl, s))]:
            bad.append(f"## {s} is empty or still the template text")
    ids, plain = criteria_ids(t["acceptance"])
    if t["acceptance"] and plain:
        bad.append(f"criterion without a stable ID (write '- [ ] X-NN: ...'): {plain[0][:80]}")
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        bad.append(f"duplicate criterion ID(s): {', '.join(dup)}")
    bad += [f"env: {k} is set by the launcher, not by a Task File" for k in t["env"] if k.startswith("AGENTFLOW_")]
    bad += [f"Allowed files '{a}' overlaps Do not touch '{d}'" for a in t["allowed"] for d in t["denied"] if overlap(a, d)]
    for s in t["setup"]:
        if not (ROOT / s["path"]).exists():
            bad.append(f"Setup {s['kind']}: {s['path']} is not in the main folder; build it there first")

    checked = t.get("checked", {}).get("id")
    for d in t["depends"]:
        if d == checked and pre_merge:
            continue  # pre-merge tester: the checked task is in review, not done
        if status.get(d) != "done":
            bad.append(f"Depends on {d} is '{status.get(d, '')}' in the ledger, needs 'done'")
    if role == "tester":
        c = t["checked"]
        if sorted(t["repos"]) != sorted(c["repos"]):
            bad.append(f"Repo {', '.join(t['repos'])} differs from the checked task's {', '.join(c['repos'])}")
        if pre_merge:
            for r, sha in t["shas"].items():
                head = git("rev-parse", "--verify", "--quiet", f"{c['branch']}^{{commit}}", cwd=repo_dir(r)) if c["branch"] else None
                if not head or not head.startswith(sha):
                    bad.append(f"branch '{c['branch']}'{' in ' + r if r else ''} is at '{head}', task verifies {sha}")
            change = parse_shas(field(c["result"], "Change"), c["repos"])
            if field(c["result"], "Outcome") != "completed":
                bad.append(f"checked task {checked} has no Result with Outcome: completed")
            elif not change or any(not change.get(r, "").startswith(sha[:7]) and not sha.startswith(change.get(r, "-"))
                                   for r, sha in t["shas"].items()):
                bad.append(f"checked task {checked} Result Change is not {t['sha']}")
        else:
            bad += [f"commit {sha}{' in ' + r if r else ''} is not merged into the main branch"
                    for r, sha in t["shas"].items() if not git_ok("merge-base", "--is-ancestor", sha, "HEAD", cwd=repo_dir(r))]
        if checked in live:
            bad.append(f"checked task {checked} still has a live worker")
    if role == "deployer":
        bad += [f"commit {sha}{' in ' + r if r else ''} is not merged into the main branch"
                for r, sha in t["shas"].items() if not git_ok("merge-base", "--is-ancestor", sha, "HEAD", cwd=repo_dir(r))]

    # other tasks: issued and not accepted (ledger) or with a worker process (runtime, also mid-launch or manual)
    open_ids = sorted({k for k, v in status.items() if v in ("in progress", "review")} | set(live))
    for oid in open_ids:
        if oid in (tid, checked):
            continue
        try:
            o = parse(oid)
        except TaskError as e:  # unknown never passes
            bad.append(f"open task {oid}: {e}")
            continue
        bad += [f"Allowed files '{a}' overlaps {oid} '{b}' (not merged yet)" for a in t["allowed"] for b in o["allowed"] if overlap(a, b)]
        blast = [b for b in graft_blast_radius(o) if not any(overlap(b, c) for c in o["allowed"])]
        bad += [f"Allowed files '{a}' overlaps {oid} '{b}' via blast radius (not merged yet)"
                for a in t["allowed"] for b in blast if overlap(a, b)]
        bad += [f"Rebuild together '{r}' is shared with {oid}" for r in t["rebuild"] if r in o["rebuild"]]
        if oid in live and t["env"].get("PORT") and t["env"].get("PORT") == o["env"].get("PORT"):
            bad.append(f"PORT={t['env']['PORT']} is used by running {oid}")

    # project rules: "## Preflight" in <flow>/docs/engineering-rules.md and/or AGENTS.md
    #   - deny: <regex>                  no Checks command or Setup line may match (local tasks)
    #   - require: <regex> => <regex>    a Checks command matching the first must match the second (local tasks)
    #   - parallel: <tool>=<n>           at most n running attempts of that tool on this machine (any task)
    #   - delegate: on                   a managed worker session may launch sub-agent attempts (run_task.py
    #                                    enforces it at launch; the default is zero helpers, and delegation
    #                                    never bypasses the launch budgets or machine capacity)
    text = Path(t["file"]).read_text(encoding="utf-8-sig")
    run = t["checks"] + bullets(section(text, "Setup"))
    for src in (FLOW_ROOT / "docs" / "engineering-rules.md",
                FLOW_ROOT / "docs" / "project-rules.md", ROOT / "AGENTS.md"):
        if not src.exists():
            continue
        for r in bullets(section(src.read_text(encoding="utf-8-sig"), "Preflight")):
            try:
                if m := re.match(r"^parallel\s*:\s*`?([a-z]+)\s*=\s*(\d+)`?$", r):
                    if tool == m.group(1):
                        busy = sorted(o for o in live if o != tid and ((last_attempt(o) or {}).get("tool") == tool))
                        if len(busy) >= int(m.group(2)):
                            bad.append(f"{tool} allows {m.group(2)} running session(s) on this machine (project rule); "
                                       f"running: {', '.join(busy)}")
                elif m := re.match(r"^deny\s*:\s*`?(.+?)`?$", r):
                    if t["target"] == "local":
                        bad += [f"'{c}' matches project deny rule '{m.group(1)}'" for c in run if re.search(m.group(1), c)]
                elif m := re.match(r"^require\s*:\s*`?(.+?)`?\s*=>\s*`?(.+?)`?$", r):
                    if t["target"] == "local":
                        bad += [f"'{c}' must match '{m.group(2)}' (project rule for '{m.group(1)}')"
                                for c in t["checks"] if re.search(m.group(1), c) and not re.search(m.group(2), c)]
                elif re.match(r"^delegate\s*:\s*`?on`?\s*$", r):
                    pass  # enforced by run_task.py at launch; nothing here to preflight
                else:
                    bad.append(f"project Preflight: unknown rule '{r}'")
            except re.error as e:
                bad.append(f"project Preflight: bad rule '{r}': {e}")
    return t, bad


def worktree_copy_problems(t):
    """A developer wrote its Result into the Task File copy inside its worktree, or committed Task Files on its
    branch. The main Task File is the only one read at acceptance; a commit under tasks/ - either layout -
    moves the branch past Change and would merge memory through a product branch. The audit covers both
    `.agentsflower/tasks/` and `.agentflow/tasks/` so a canonical-layout branch cannot smuggle a Task File
    commit past it (and a legacy worktree copy is still caught). The product _template.md is template-owned,
    not a Task File, so it is excluded under both layouts; Task Files and .runtime/ state stay flagged."""
    bad = []
    layouts = (".agentsflower/tasks", ".agentflow/tasks")
    for c in t["checkouts"]:
        copy = Path(c["path"]) / t["rel"]
        if copy.is_file() and section(copy.read_text(encoding="utf-8-sig"), "Result").strip() and not t["result"].strip():
            bad.append(f"Result written in the worktree copy {copy}, not in {t['file']}: copy it there verbatim, "
                       "and drop any commit of it from the branch (protocol: Runtime state)")
        main = git("rev-parse", "--abbrev-ref", "HEAD", cwd=c["repo"]) or "main"
        if Path(c["path"]).is_dir():
            # Walk unique commits without path-limited history simplification. Ordinary commits
            # include edits later reverted; merges count only changes to the automatic merge.
            commits = git("rev-list", "--parents", f"{main}..HEAD", cwd=c["path"])
            for line in commits.splitlines():
                sha, *parents = line.split()
                if len(parents) > 2:
                    bad.append(f"cannot audit octopus merge {sha}: use two-parent merges")
                    continue
                args = (("show", "--remerge-diff", "--format=", "--name-only", sha) if len(parents) == 2
                        else ("diff-tree", "-r", "--root", "--no-commit-id", "--name-only", sha))
                result = subprocess.run(["git", *args, "--", *layouts,
                                         *(f":(exclude){d}/_template.md" for d in layouts)], cwd=c["path"],
                                        capture_output=True, text=True, encoding="utf-8", errors="replace")
                if result.returncode:
                    bad.append(f"cannot audit Task Files in {sha}: {result.stderr.strip()}")
                elif names := [n for n in result.stdout.splitlines() if n.strip()]:
                    bad.append(f"branch {t['branch']} commits Task Files ({sha}): "
                               f"{', '.join(names)}: only the main folder holds them")
    return bad


def endcheck(tid):
    """Compare the end of an attempt with its baseline. Returns the violations."""
    att = last_attempt(tid)
    if not att or "baseline" not in att:
        return ["no attempt baseline in runtime state"]
    t, then = parse(tid), att["baseline"]
    now = baseline(t)
    bad = []
    if now["taskHash"] != then.get("taskHash"):
        bad.append("Task File changed above ## Result")
    if t["role"] == "developer":
        bad += worktree_copy_problems(t)
    if t["role"] == "tester":
        c = t["checked"]
        if now["checkedRef"] != then.get("checkedRef"):
            bad.append(f"review isolation: branch {c['branch']} moved")
        if now["checkedTree"] != then.get("checkedTree"):
            bad.append(f"review isolation: worktree {c['worktree']} changed")
        if now["checkedFileHash"] != then.get("checkedFileHash"):
            bad.append(f"review isolation: Task File of {c['id']} changed")
    return bad


def shell(cmd):
    if os.name == "nt":
        return [shutil.which("pwsh") or "powershell", "-NoProfile", "-Command", cmd]
    return ["sh", "-c", cmd]


def run_checks(t, cwd, log, cmds=None):
    env = {**os.environ, **(t.get("env") or {}), "AGENTFLOW_TARGET": "local"}
    out = []
    with open(log, "a", encoding="utf-8") as fh:
        for c in (t.get("checks") or []) if cmds is None else cmds:
            fh.write(f"\n$ {c}\n")
            fh.flush()
            r = subprocess.run(shell(c), cwd=cwd, env=env, stdout=fh, stderr=subprocess.STDOUT)
            out.append({"cmd": c, "exit": r.returncode})
    return out


def verdict_problems(result):
    v = field(result, "Verdict")
    if v not in VERDICTS:
        return [f"Result Verdict '{v}': expected {' | '.join(VERDICTS)}"], v
    found = re.findall(r"(?m)^[ \t]*-.*?[ \t]-[ \t](pass|partial|unverified|fail)\b", result)  # "- <criterion> - <verdict> - ..."
    found += re.findall(rf"(?m)^[ \t]*-[ \t]*{CRIT}[ \t]*:[ \t]*(pass|partial|unverified|fail)\b", result)  # "- <id>: <verdict> - ..."
    worst = max(found, key=VERDICTS.index) if found else None
    if worst and VERDICTS.index(worst) > VERDICTS.index(v):
        return [f"Verdict {v} but a criterion is {worst} (overall = worst criterion)"], v
    return [], v


def path_looking(tok):
    """A bare token that reads like a path: `a/b`, `a\\b` or a dotted name (not a version number)."""
    return ("/" in tok or "\\" in tok
            or (re.match(r"^\.?[\w-]+(\.[\w-]+)+$", tok) and not re.match(r"^\d+(\.\d+)+$", tok)))


def repo_relative(tok, bases):
    """A token plausibly names a repository path: explicit path syntax (`./`, `../`, a root or a
    drive), a first segment that is a top-level folder, or a path that exists on disk."""
    rel = re.sub(r"^\./", "", tok.replace("\\", "/")).rstrip("/")
    if not rel:
        return False
    if re.match(r"^([a-zA-Z]:[\\/]|/|~)", tok) or rel == ".." or rel.startswith("../"):
        return True
    return any((b / rel.split("/", 1)[0]).is_dir() or (b / rel).exists() for b in bases)


# an evidence claim: `evidence:`/`evidence=` (optionally "evidence file(s)") before the path(s)
EVIDENCE = re.compile(r"(?i)\bevidence(?:\s+files?)?\s*[:=]")


def evidence_tokens(text, bases):
    """Tokens the line claims as evidence: path-looking words after an `evidence:`/`evidence=`
    marker, or a bare list of repository paths (only `and`/`or` between them). Path-looking prose
    elsewhere - `verify/done`, `launch.argv`, where a schema lives - is a mention, not a claim."""
    m = EVIDENCE.search(text)
    toks = []
    for mm in re.finditer(r"`([^`]+)`|'([^']+)'|\"([^\"]+)\"|([^\s`'\"),;]+)",
                          text[m.end():] if m else text):
        tok = next(g for g in mm.groups() if g is not None).strip().rstrip(".,;:")
        if tok:
            toks.append(tok)
    if m:
        return [t for t in toks if path_looking(t)]
    if all(repo_relative(t, bases) or t.lower() in ("and", "or") for t in toks):
        return [t for t in toks if repo_relative(t, bases)]
    return []


def evidence_problems(t, outcomes):
    """Every path claimed as evidence stays inside the task's scope and exists. Scope = the task's
    Allowed files (a tester: the checked task's) plus this task's own files under tasks/.runtime/."""
    if t["role"] == "developer":
        scope, where = t["allowed"], Path(t["worktree"] or "")
    elif t["role"] == "tester":
        scope, where = t["checked"]["allowed"], Path(t["checked"]["worktree"])
    else:
        scope, where = t["allowed"], None
    bases = [where, ROOT] if where else [ROOT]
    bad = []
    for cid, (verdict, ev) in outcomes.items():
        for tok in evidence_tokens(ev, bases):
            rel = re.sub(r"^\./", "", tok.replace("\\", "/"))
            if re.match(r"^([a-zA-Z]:[\\/]|/|~)", tok) or rel == ".." or rel.startswith("../"):
                bad.append(f"criterion {cid}: evidence '{tok}' is outside the task's scope")
            elif rel.lower().startswith((".agentflow/tasks/.runtime/", ".agentsflower/tasks/.runtime/")):
                name = rel.rsplit("/", 1)[-1]
                if not name.startswith(t["id"] + "."):
                    bad.append(f"criterion {cid}: evidence '{tok}' is outside the task's scope "
                               f"(.runtime file {name} belongs to another task)")
                elif not (ROOT / rel).exists():
                    bad.append(f"criterion {cid}: evidence '{tok}' not found under {FLOW_NAME}/")
            elif not any(overlap(a, rel.lower()) for a in scope):
                bad.append(f"criterion {cid}: evidence '{tok}' is outside the task's scope")
            elif where is None:
                bad.append(f"criterion {cid}: evidence '{tok}' has no artifact folder to exist in")
            elif not (where / rel).exists():
                bad.append(f"criterion {cid}: evidence '{tok}' not found in {where}")
    return bad


def criteria_map(t, outcomes):
    return {cid: outcomes[cid][0] for cid in t["criteria"] if cid in outcomes}


def base_heads(t):
    """The main-branch HEAD per task repository at evaluation time - the base the evidence binds to."""
    return {r: git("rev-parse", "HEAD", cwd=repo_dir(r)) for r in t["repos"]}


def setup_links(t):
    """The `Setup - link:` paths a detached trial tree materializes as junctions to the main folder."""
    return [s["path"] for s in t.get("setup") or [] if s.get("kind") == "link"]


def make_link(src, dst):  # run_task.make_link mirrored: the launcher creates the same junctions
    if os.name == "nt":
        r = subprocess.run(f'{os.environ.get("COMSPEC", "cmd.exe")} /d /s /c mklink /J '
                           + subprocess.list2cmdline([str(dst), str(src)]), capture_output=True, text=True)
        if r.returncode:
            raise TaskError(f"mklink /J failed for {dst}: {(r.stdout + r.stderr).strip()}")
    else:
        os.symlink(str(src), str(dst))


def remove_link(p):
    """Unlink one junction/symlink without following it (run_task.remove_setup_links mirrored):
    `git worktree remove` would follow it and empty the target, the main folder's copy."""
    try:
        st = p.lstat()
    except OSError:
        return
    if not (p.is_symlink() or getattr(st, "st_file_attributes", 0) & 0x400):  # FILE_ATTRIBUTE_REPARSE_POINT
        return
    if p.is_symlink():
        p.unlink()
    else:
        p.rmdir()


@contextlib.contextmanager
def detached_trees(refs, links=()):
    """refs {repo: commit-ish} checked out as detached worktrees under one temp container (the single
    repository "" uses the container itself); `Setup - link:` junctions are materialized inside the
    trees after checkout, unlinked before the worktrees are removed on exit."""
    made, linked = [], []
    with tempfile.TemporaryDirectory() as tmp:
        try:
            for r, ref in refs.items():
                dest = str(Path(tmp) / r) if r else tmp
                m = subprocess.run(["git", "-C", str(repo_dir(r)), "worktree", "add", "--detach", dest, ref],
                                   capture_output=True, text=True, encoding="utf-8", errors="replace")
                if m.returncode:
                    raise TaskError(f"cannot check out a tree{' in ' + r if r else ''}: "
                                    f"{(m.stderr or m.stdout).strip()}")
                made.append((r, dest))
            for rel in links:
                src, dst = ROOT / rel, Path(tmp) / rel
                if dst.exists() or dst.is_symlink():
                    continue
                dst.parent.mkdir(parents=True, exist_ok=True)
                make_link(src, dst)
                linked.append(dst)
            yield Path(tmp)
        finally:
            for p in linked:
                remove_link(p)
            for r, dest in made:
                subprocess.run(["git", "-C", str(repo_dir(r)), "worktree", "remove", "--force", dest],
                               capture_output=True)
                subprocess.run(["git", "-C", str(repo_dir(r)), "worktree", "prune"], capture_output=True)


def integrated_problems(t, shas, log):
    """Trial-merge the branch onto the current base per repository (`git merge-tree`, plus a temporary
    commit for the merged tree - nothing is checked out or referenced) and run ## Checks on the combined
    merged trees (E-03). -> (problems, checks run on the integrated result, refs per repository)."""
    refs, problems = {}, []
    for r in t["repos"]:
        if git_ok("merge-base", "--is-ancestor", shas[r], "HEAD", cwd=repo_dir(r)):
            refs[r] = git("rev-parse", "HEAD", cwd=repo_dir(r))
            continue
        m = subprocess.run(["git", "-C", str(repo_dir(r)), "merge-tree", "--write-tree", "HEAD", t["branch"]],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if m.returncode:
            detail = (m.stderr or m.stdout).strip().splitlines()
            problems.append(f"integrated check{' in ' + r if r else ''}: the branch does not merge onto the "
                            f"current base (conflict: {detail[-1] if detail else 'merge-tree failed'})")
            continue
        cid = git("commit-tree", m.stdout.splitlines()[0], "-p", "HEAD", "-p", shas[r],
                  "-m", f"{t['id']}: trial merge for the integrated check", cwd=repo_dir(r))
        if not cid:
            problems.append(f"integrated check{' in ' + r if r else ''}: cannot commit the trial-merge tree")
            continue
        refs[r] = cid
    checks = []
    if refs and not problems:
        with detached_trees(refs, setup_links(t)) as d:
            checks = run_checks(t, d, log)
    return problems, checks, refs


def base_failing(t, cmds, log):
    """Which of these failing check commands also fail on the current base (E-05: failing before this
    change)? -> the set of commands that fail there too."""
    refs = {r: h for r in t["repos"] if (h := git("rev-parse", "HEAD", cwd=repo_dir(r)))}
    if not refs or not cmds:
        return set()
    with detached_trees(refs, setup_links(t)) as d:
        ran = run_checks(t, d, log, cmds=[c["cmd"] for c in cmds])
    return {c["cmd"] for c in ran if c["exit"]}


def verify_records(tid):
    """The task's verify-record list (loaded or empty) plus where a new record's log goes."""
    RUNTIME.mkdir(parents=True, exist_ok=True)
    vpath = RUNTIME / f"{tid}.verify.json"
    try:
        records = ledger.check_verify(json.loads(vpath.read_text(encoding="utf-8"))) if vpath.exists() else []
    except (OSError, ValueError) as e:
        raise TaskError(f"cannot read verify records {vpath.name}: {e}")
    n = len(records) + 1
    return vpath, records, n, RUNTIME / f"{tid}.verify.{n}.log"


def new_record(tid, n, t, att, sha, shas, bad, checks, flagged, outcomes, log, extra=None):
    rec = {"n": n, "taskId": tid, "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "attempt": att.get("n") if att else None, "role": t["role"], "headerHash": t["headerHash"],
           "sha": sha, "shas": shas, "base": base_heads(t), "criteria": criteria_map(t, outcomes),
           "checksHash": checks_hash(t),
           "target": t["target"], "ok": not bad, "problems": bad, "checks": checks,
           "checksTouchedByTask": flagged, "log": str(log) if checks else None}
    if extra:
        rec.update(extra)
    return rec


def delegation_allowed():
    """Project opt-in for nested launches: a '- delegate: on' bullet under a ## Preflight section of a
    project rule file. The default is zero helpers; a delegated launch still obeys every launch budget
    and the machine capacity claim."""
    for src in (FLOW_ROOT / "docs" / "engineering-rules.md",
                FLOW_ROOT / "docs" / "project-rules.md", ROOT / "AGENTS.md"):
        if not src.exists():
            continue
        for r in bullets(section(src.read_text(encoding="utf-8-sig"), "Preflight")):
            if re.match(r"^delegate\s*:\s*`?on`?\s*$", r):
                return True
    return False


def checks_hash(t):
    """One hash over every input a `done` PASS depends on beyond artifact and base: the ## Checks
    commands, the task's env block and the interpreter that runs them. A record whose checksHash
    differs - or has none (evidence predates the binding) - is not reusable: the same artifact under
    a changed check definition or a changed runtime is a new measurement."""
    interp = ([shutil.which("pwsh") or "powershell", "-NoProfile", "-Command"] if os.name == "nt"
              else ["sh", "-c"])
    blob = json.dumps({"checks": t.get("checks") or [], "env": t.get("env") or {},
                       "os": os.name, "shell": interp}, sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()


def referenced_artifact(tid):
    """The artifact a 'none - T-NNN' reason claims as already verified: a tester's Verifies commits (only
    a 'pass' Verdict verifies anything) or a developer's Result Change. -> {repo: sha} or None."""
    try:
        rt = parse(tid)
    except TaskError:
        return None
    if rt["role"] == "tester":
        return full_shas(rt["shas"]) if field(rt["result"], "Verdict") == "pass" else None
    if rt["role"] == "developer":
        sh = parse_shas(field(rt["result"], "Change"), rt["repos"])
        return full_shas(sh) if sh else None
    return None


def none_ref_problems(ind, shas, changed):
    """'none - T-NNN' claims the branch lands an artifact an earlier task already verified: every named
    task must be done, every path the carrier changed (vs its main merge-base) must sit inside a
    reference's own 'main...<sha>' change set, and the carrier's content there must equal a covering
    reference's - it only carries, never edits. A 'none - <plain reason>' keeps today's rule."""
    refs = sorted(set(re.findall(r"T-\d+", ind)))
    if not refs:
        return []
    led = ledger_rows()
    artifacts, bad = {}, []
    for ref in refs:
        st = (led.get(ref) or {}).get("Status")
        if st != "done":
            bad.append(f"Independent check 'none' cites {ref}, which is '{st or 'not in the ledger'}', not done")
        elif (art := referenced_artifact(ref)) is None:
            bad.append(f"Independent check 'none' cites {ref}, which names no verified artifact: "
                       "needs a fresh independent check (Independent check: tester)")
        else:
            artifacts[ref] = art
    if bad:
        return bad
    for r, rsha in shas.items():
        main = main_branch(r)
        covered, differs = {}, {}
        for ref, art in artifacts.items():
            if r not in art:
                continue
            covered[ref] = set((git("diff", "--name-only", f"{main}...{art[r]}", cwd=repo_dir(r)) or "").splitlines())
            differs[ref] = set((git("diff", "--name-only", f"{art[r]}..{rsha}", cwd=repo_dir(r)) or "").splitlines())
        for p in changed.get(r, []):
            covering = [ref for ref in covered if p in covered[ref]]
            if not covering:
                bad.append(f"changed file outside the verified change set of {', '.join(artifacts)}: {p}: "
                           "needs a fresh independent check (Independent check: tester)")
            elif all(p in differs[ref] for ref in covering):
                bad.append(f"merge resolution differs from the verified artifact ({p}): "
                           "needs a fresh independent check (Independent check: tester)")
    return bad


# --- verify: acceptance evidence for one task (protocol: Acceptance)
def evaluate(tid):
    """The gates verify and done share, before ## Checks run: attempt state, Task File hash, Outcome
    completed, one outcome line per required criterion (developer/deployer at 'pass'), evidence paths
    in scope and existing, and the role-specific artifact gates. -> (t, att, bad, sha, shas, flagged, outcomes)"""
    t = parse(tid)
    att = last_attempt(tid)
    bad, flagged = [], []

    if not att:
        bad.append(f"no attempt in runtime state (every attempt starts through {FLOW_NAME}/tools/run-task.ps1)")
    elif att.get("status") != "exited":
        bad.append(f"last attempt {att.get('n')} is '{att.get('status')}', needs 'exited'")
    if att and att.get("baseline", {}).get("taskHash") != t["headerHash"]:
        bad.append("Task File changed above ## Result since the attempt started")
    outcome = result_field(t, "Outcome")
    if outcome != "completed":
        bad.append(f"Result Outcome is '{outcome}', needs 'completed'")
    outcomes = outcome_lines(t["result"])
    for cid in t["criteria"]:
        if cid not in outcomes:
            bad.append(f"criterion {cid} has no outcome line in the Result "
                       f"('- {cid}: pass | partial | unverified | fail - <evidence>')")
        elif t["role"] != "tester" and outcomes[cid][0] != "pass":
            bad.append(f"criterion {cid} is '{outcomes[cid][0]}' - a verdict worse than pass cannot be ignored")
    bad += evidence_problems(t, outcomes)
    sha, shas = t.get("sha"), t.get("shas")

    if t["role"] == "developer":
        if not t["checks"]:
            bad.append("## Checks gives no executable commands (a check bullet must wrap the "
                       "command in backticks): the task cannot pass as checked")
        shas = parse_shas(result_field(t, "Change"), t["repos"])
        sha = None
        if not shas:
            bad.append('Result needs "Change: <commit SHA>"' if t["repos"] == [""] else
                       f'Result needs "Change: {", ".join(r + "@<SHA>" for r in t["repos"])}"')
        else:
            changed, changed_by = [], {}
            for r in list(shas):  # a short SHA in the Result: record the full one, as the ledger and testers expect
                if len(shas[r]) < 40:
                    shas[r] = (git("rev-parse", "--verify", "--quiet", f"{shas[r]}^{{commit}}", cwd=repo_dir(r)) or shas[r]).lower()
            sha = sha_text(shas)
            for r, rsha in shas.items():
                where = f" in {r}" if r else ""
                wt = Path(sub_path(t["worktree"] or "", r))
                if (head := git("rev-parse", "--verify", "--quiet", f"{t['branch']}^{{commit}}", cwd=repo_dir(r))) is None or not head.startswith(rsha):
                    bad.append(f"branch {t['branch']}{where} is at '{head}', Result Change is {rsha}")
                elif not wt.exists() or not (git("rev-parse", "HEAD", cwd=wt) or "").startswith(rsha) or git("status", "--porcelain", cwd=wt):
                    bad.append(f"worktree {wt} must exist, be clean and at {rsha}")
                else:
                    prefix = f"{r.lower()}/" if r else ""
                    changed_by[r] = [p for p in (git("diff", "--name-only", f"{main_branch(r)}...{rsha}", cwd=repo_dir(r)) or "").splitlines() if p]
                    changed += [prefix + p.lower() for p in changed_by[r]]
            if not bad:
                bad += [f"changed file outside Allowed files: {p}" for p in changed if not any(overlap(a, p) for a in t["allowed"])]
                flagged = [p for p in changed if any(p in c.replace("\\", "/").lower() for c in t["checks"])]
                ind = t["independent"] or ""
                if ind.startswith("tester"):
                    want = (tid, sha_text(shas))
                    ok_testers = [k for k, row in ledger_rows().items() if row.get("Status") == "done" and row.get("Role") == "tester"
                                  and _verifies(k) == want]
                    if not ok_testers:
                        bad.append(f"independent check pending: no done tester task with Verdict pass for {tid} @ {want[1]}")
                elif ind.startswith("none"):
                    bad += none_ref_problems(ind, shas, changed_by)
                else:
                    bad.append('Task File needs "Independent check: tester | none - <reason>"')
    elif t["role"] == "tester":
        vb, v = verdict_problems(t["result"])
        bad += vb
    elif t["role"] == "deployer":
        if result_field(t, "Deployment") != "deployed":
            bad.append(f"Result Deployment is '{result_field(t, 'Deployment')}', needs 'deployed'")
        if not re.search(r"\bpass\b", result_field(t, "Smoke") or ""):
            bad.append("Result Smoke is not pass")
        if t["target"] == "prod":
            ap = result_field(t, "Approval") or ""
            short = sha_text(t["shas"], short=True)
            if not (re.search(r"source=human\b.*target=prod\b", ap) and re.search(r"\bat=\S+", ap)
                    and all(v[:7] in ap for v in t["shas"].values())):
                bad.append(f'prod needs "Approval: source=human target=prod sha={short} at=<time>" from the human in the Deployer session')
    return t, att, bad, sha, shas, flagged, outcomes


def verify(tid):
    vpath, records, n, log = verify_records(tid)
    t, att, bad, sha, shas, flagged, outcomes = evaluate(tid)
    checks = []
    if t["role"] == "developer" and not bad:
        checks = run_checks(t, Path(t["worktree"]), log)
        bad += [f"check failed (exit {c['exit']}): {c['cmd']}" for c in checks if c["exit"]]
    rec = new_record(tid, n, t, att, sha, shas, bad, checks, flagged, outcomes, log)
    records.append(rec)
    write_atomic(vpath, records)
    print(f"{tid} verify #{n}: {'PASS' if not bad else 'FAIL'} (sha {sha}, attempt {rec['attempt']})")
    for b in bad:
        print(f"  - {b}")
    for c in checks:
        print(f"  check exit {c['exit']}: {c['cmd']}")
    if flagged:
        print(f"  note: Checks use files changed by this task ({', '.join(flagged)}): read that diff before accepting")
    return not bad


def bound_record(records, tid, att, t, sha, base):
    """A `done` PASS still bound to this task, attempt, requirements, artifact and base - reusable
    evidence, not re-measurement. A plain `verify` record is not reusable here: it never ran the
    integrated-result check."""
    return next((r for r in reversed(records)
                 if r.get("ok") is True and r.get("gate") == "done"
                 and r.get("taskId") == tid and att and r.get("attempt") == att.get("n")
                 and r.get("headerHash") == t["headerHash"] and r.get("sha") == sha and r.get("base") == base
                 and r.get("checksHash") == checks_hash(t)),  # missing on legacy records: never matches
                None)


# --- done: the single completion check (protocol: Acceptance), callable by acceptance, the launcher
# --- and an optional platform hook; structured pass/fail, not just an exit code.
def done(tid, out=None):
    vpath, records, n, log = verify_records(tid)
    t, att, bad, sha, shas, flagged, outcomes = evaluate(tid)
    problems, checks, pre = list(bad), [], []
    base = base_heads(t)
    criteria = criteria_map(t, outcomes)

    if t["role"] == "developer" and not bad:
        reused = bound_record(records, tid, att, t, sha, base)
        if reused:
            write(out, {"task": tid, "ok": True, "reused": 1, "problems": [], "sha": sha,
                        "criteria": reused.get("criteria") or criteria, "checks": reused.get("checks") or [],
                        "preExisting": reused.get("preExisting") or [], "verifyRecord": reused.get("n")})
            print(f"{tid} done: PASS (verify record #{reused.get('n')} still bound to this artifact and base)")
            return True
        checks = run_checks(t, Path(t["worktree"]), log)
        fails = [(c, "the artifact") for c in checks if c["exit"]]
        if not fails:
            ip, ic, _refs = integrated_problems(t, shas, log)
            problems += ip
            checks += ic
            fails += [(c, "the integrated result") for c in ic if c["exit"]]
        if fails:
            stale = base_failing(t, [c for c, _ in fails], log)
            for c, where in fails:
                tag = ("pre-existing failure (the current base fails it too)"
                       if c["cmd"] in stale else "introduced by this change")
                problems.append(f"check failed on {where} (exit {c['exit']}): {c['cmd']} - {tag}")
                if c["cmd"] in stale:
                    pre.append(c["cmd"])

    rec = new_record(tid, n, t, att, sha, shas, problems, checks, flagged, outcomes, log,
                     extra={"gate": "done", "preExisting": pre})
    records.append(rec)
    write_atomic(vpath, records)
    write(out, {"task": tid, "ok": rec["ok"], "reused": 0, "problems": problems, "sha": sha,
                "criteria": criteria, "checks": checks, "preExisting": pre, "verifyRecord": n})
    print(f"{tid} done #{n}: {'PASS' if rec['ok'] else 'FAIL'} (sha {sha}, attempt {rec['attempt']})")
    for p in problems:
        print(f"  - {p}")
    return rec["ok"]


def full_shas(shas):
    """{repo: sha} with every (possibly short) SHA resolved to its full commit id, so two spellings of
    the same commit compare equal - and two different commits never do."""
    return {r: (git("rev-parse", "--verify", "--quiet", f"{v}^{{commit}}", cwd=repo_dir(r)) or v).lower()
            for r, v in (shas or {}).items()}


def _verifies(tid):  # (checked id, exact commits) of a tester task whose Result Verdict is pass, else None
    try:
        t = parse(tid)
    except TaskError:
        return None
    if t["role"] != "tester" or field(t["result"], "Verdict") != "pass":
        return None
    return t["checked"]["id"], sha_text(full_shas(t["shas"]))


def stage_equivalents():
    """Explicitly reviewed check-command equivalents: {original command: command to run today} in
    state/stage-check-equivalents.json - project memory a template update never touches. Entries are
    written by a human review of a historical contract, never guessed by the gate."""
    p = FLOW_ROOT / "state" / "stage-check-equivalents.json"
    if not p.exists():
        return {}
    try:
        data = json.loads(p.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        raise TaskError(f"cannot read {p.name}: {e}")
    if not isinstance(data, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in data.items()):
        raise TaskError(f"{p.name} must be a JSON object mapping the original check command to its equivalent")
    return data


CHECK_PATH = re.compile(r"[A-Za-z0-9_./\\-]*\.agent(?:sflower|flow)[/\\][\w./\\-]+")


def stage_check_equivalent(cmd):
    """The command a Stage revalidation actually runs for a contract check written against another
    layout -> (command, note). Order: an explicit reviewed equivalent from state/stage-check-equivalents.json,
    then the mechanical layout rewrite when every layout path the rewritten command names exists on disk.
    -> (None, reason) when neither holds: layout drift without a reviewed equivalent."""
    explicit = stage_equivalents().get(cmd)
    if explicit:
        return explicit, f"explicit equivalent of '{cmd}'"
    other = ".agentflow/" if FLOW_NAME == ".agentsflower" else ".agentsflower/"
    if other not in cmd.replace("\\", "/") + "/" and FLOW_NAME + "/" not in cmd.replace("\\", "/") + "/":
        return cmd, None  # names no layout path: run the contract verbatim
    rewritten = cmd.replace(other, FLOW_NAME + "/").replace(other.replace("/", "\\"), FLOW_NAME + "\\")
    if rewritten == cmd:
        return cmd, None
    missing = [m.group(0) for m in CHECK_PATH.finditer(rewritten)
               if not (ROOT / m.group(0).replace("\\", "/")).exists()]
    if missing:
        return None, f"no current-layout equivalent for '{cmd}' (missing: {', '.join(sorted(set(missing)))})"
    return rewritten, f"current-layout equivalent of '{cmd}'"


def stage(n):
    rows = [r for r in ledger_rows().values() if r.get("Stage") == str(n) and r.get("Status") not in ("rejected", "cancelled")]
    bad = [f"{r['ID']} is '{r['Status']}', needs 'done'" for r in rows if r["Status"] != "done"]
    if not rows:
        bad.append(f"no tasks for Stage {n} in the ledger")
    log = RUNTIME / f"stage-{n}.log"
    RUNTIME.mkdir(parents=True, exist_ok=True)
    log.write_text("", encoding="utf-8")
    with open(log, "a", encoding="utf-8") as fh:
        for r in rows:
            try:
                t = parse(r["ID"])
            except TaskError as e:
                bad.append(f"{r['ID']}: {e}")
                continue
            if t["role"] != "developer":
                continue
            cmds, notes = [], []
            for c in t["checks"]:
                run_as, note = stage_check_equivalent(c)
                if run_as is None:
                    bad.append(f"{r['ID']} check is layout drift without a reviewed equivalent: {note}")
                else:
                    cmds.append(run_as)
                    if note:
                        notes.append(f"{r['ID']} equivalent: {run_as} <- {note}")
            for line in notes:
                fh.write(f"# {line}\n")
            t_run = {**t, "checks": cmds}
            for c in run_checks(t_run, ROOT, fh.name):
                if c["exit"]:
                    label = " (equivalent of the contract check)" if c["cmd"] not in t["checks"] else ""
                    bad.append(f"{r['ID']} check failed on {main_branch()} (exit {c['exit']}): {c['cmd']}{label}")
    print(f"Stage {n}: {'PASS' if not bad else 'FAIL'} ({len(rows)} tasks, log {log})")
    for b in bad:
        print(f"  - {b}")
    return not bad


def portable(obj):
    """JSON for run-task.ps1: PowerShell's ConvertFrom-Json rejects an empty property name, and the single repository's
    key is "" - write it as "." (a JSON reader in Python sees the same data either way)."""
    if isinstance(obj, dict):
        return {(k if k != "" else "."): portable(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [portable(v) for v in obj]
    return obj


def write(out, obj):
    data = json.dumps(portable(obj), indent=2)
    if out:
        p = Path(out)  # temp + replace: the launcher's hand-off file is never read half-written
        tmp = p.with_suffix(p.suffix + ".tmp")
        tmp.write_text(data, encoding="utf-8")
        os.replace(tmp, p)
    else:
        print(data)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("task", "preflight", "endcheck", "verify", "done"):
        p = sub.add_parser(name)
        p.add_argument("id")
        p.add_argument("--out")
        if name == "preflight":
            p.add_argument("--manual", action="store_true")
            p.add_argument("--live", default="")
            p.add_argument("--tool", help="the tool about to be launched (project rule parallel)")
    sub.add_parser("stage").add_argument("n")
    a = ap.parse_args()
    try:
        if a.cmd == "task":
            t = parse(a.id)
            t["baseline"] = baseline(t)
            write(a.out, t)
        elif a.cmd == "preflight":
            t, bad = preflight(a.id, a.manual, {x for x in a.live.split(",") if x}, a.tool)
            write(a.out, {"ok": not bad, "problems": bad, "task": t})
            return 0 if not bad else 1
        elif a.cmd == "endcheck":
            write(a.out, {"violations": endcheck(a.id)})
        elif a.cmd == "verify":
            return 0 if verify(a.id) else 1
        elif a.cmd == "done":
            return 0 if done(a.id, a.out) else 1
        elif a.cmd == "stage":
            return 0 if stage(a.n) else 1
    except TaskError as e:
        print(f"gate: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
