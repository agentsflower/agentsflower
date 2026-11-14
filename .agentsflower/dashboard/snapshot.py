#!/usr/bin/env python3
"""Versions of the dashboard itself: save, list, restore.

  python .agentsflower/dashboard/snapshot.py save [name]        save the current sources and pages as a new version
  python .agentsflower/dashboard/snapshot.py list               list versions
  python .agentsflower/dashboard/snapshot.py restore vN         restore the sources of version vN (the current state is
                                                  saved first as "before-restore"), then rebuild

A version = a copy of build.py, the templates, common.*, filterbar.*, roadmap.* + the built
out/index.html, out/graph.html and out/roadmap.html.
Open an old version without restoring: .agentsflower/dashboard/versions/vN-.../index.html, graph.html, roadmap.html.
Versions live in .agentsflower/dashboard/versions/ and in .gitignore; the sources themselves are committed with the template.
Save a version before every noticeable dashboard change.
A source or page missing at save time is reported on stdout and recorded in the version's NOTE.txt.
Restore refuses a corrupt or truncated version before any live file changes; a restore that fails
midway puts the complete previous state back, so the dashboard is never a half-old half-new mix.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERS = HERE / "versions"
OUT = HERE / "out"
SOURCES = ["build.py", "template.html", "graph_template.html", "roadmap_template.html",
           "filterbar.css", "filterbar.js", "common.css", "common.js", "roadmap.css", "roadmap.js"]
PAGES = ["index.html", "graph.html", "roadmap.html"]


def numbers():
    out = []
    for d in VERS.glob("v*"):
        m = re.match(r"v(\d+)", d.name)
        if m:
            out.append(int(m.group(1)))
    return sorted(out)


def save(name=""):
    VERS.mkdir(exist_ok=True)
    n = (numbers() or [0])[-1] + 1
    slug = re.sub(r"[^\w-]+", "-", name.strip(), flags=re.U).strip("-")
    d = VERS / (f"v{n}-{datetime.now():%Y%m%d-%H%M}" + (f"-{slug}" if slug else ""))
    d.mkdir()
    missing = []
    for f in SOURCES:
        if (HERE / f).exists():
            shutil.copy2(HERE / f, d / f)
        else:
            missing.append(f)
    for f in PAGES:
        if (OUT / f).exists():
            shutil.copy2(OUT / f, d / f)
        else:
            missing.append("out/" + f)
    note = name or "(untitled)"
    if missing:
        print("missing from snapshot:", ", ".join(missing))
        note += "\nmissing: " + ", ".join(missing)
    (d / "NOTE.txt").write_text(note, encoding="utf-8")
    print("saved:", d.name)
    return d


def lst():
    if not VERS.exists():
        print("no versions yet")
        return
    for d in sorted(VERS.glob("v*"), key=lambda p: int(re.match(r"v(\d+)", p.name).group(1))):
        note = (d / "NOTE.txt").read_text(encoding="utf-8") if (d / "NOTE.txt").exists() else ""
        print(f"{d.name:45} {note}")


def restore(v):
    m = next((d for d in VERS.glob(f"{v}-*") if d.is_dir()), None) or next((d for d in VERS.glob(f"{v}") if d.is_dir()), None)
    if not m:
        sys.exit(f"version {v} not found; see list")
    files = [f for f in SOURCES if (m / f).exists()]
    corrupt = [f for f in files if not (m / f).is_file() or (m / f).stat().st_size == 0]
    if not files or corrupt:
        sys.exit(f"version {m.name} is corrupt, restore refused: "
                 + (", ".join(corrupt) if corrupt else "no dashboard sources"))
    save("before-restore")
    tmp = Path(tempfile.mkdtemp(prefix=".restore-", dir=str(HERE)))  # same drive as the live files
    try:
        staged = tmp / "staged"
        staged.mkdir()
        for f in files:  # the complete set must copy out of the version before the first live write
            shutil.copy2(m / f, staged / f)
        old = tmp / "old"
        (old / "out").mkdir(parents=True)
        for f in files:
            if (HERE / f).exists():
                shutil.copy2(HERE / f, old / f)
        for f in PAGES:
            if (OUT / f).exists():
                shutil.copy2(OUT / f, old / "out" / f)
        try:
            for f in files:
                shutil.copy2(staged / f, HERE / f)
            subprocess.run([sys.executable, str(HERE / "build.py")], check=True)
        except Exception:  # a mid-restore error: put the complete old state back
            for f in files:
                if (old / f).exists():
                    os.replace(old / f, HERE / f)
                else:
                    (HERE / f).unlink(missing_ok=True)
            for f in PAGES:
                if (old / "out" / f).exists():
                    os.replace(old / "out" / f, OUT / f)
                else:
                    (OUT / f).unlink(missing_ok=True)
            print("restore failed, kept the previous state")
            raise
        for f in SOURCES:
            if f not in files:
                print("not in", m.name + ", left unchanged:", f)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("restored from", m.name)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "save":
        save(" ".join(sys.argv[2:]))
    elif cmd == "list":
        lst()
    elif cmd == "restore" and len(sys.argv) > 2:
        restore(sys.argv[2])
    else:
        print(__doc__)
