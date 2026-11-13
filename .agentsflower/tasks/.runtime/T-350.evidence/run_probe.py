"""T-350 probe driver: run the failing watchdog test while teeing every launch() subprocess's
captured stdout/stderr through to the real stderr so the T350: lines inside the watchdog
process become observable. After the watchdog launch, report the recorded managed-descendant
pid (the test writes it to <tmp>/wd-child.pid) with its liveness, image name, recorded parent
and live parent chain. No source change; instrumentation lives in the worktree's run_task.py
(uncommitted)."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".agentsflower" / "tests"))
sys.path.insert(0, str(ROOT / ".agentsflower" / "tools"))
import run_task  # noqa: E402
import test_worker_watchdog as T  # noqa: E402

_orig_launch = T.WorkerWatchdogTests.launch


def names():
    out = {}
    r = subprocess.run(["tasklist", "/fo", "csv", "/nh"], capture_output=True, text=True)
    for line in r.stdout.splitlines():
        parts = line.strip().strip('"').split('","')
        if len(parts) >= 2 and parts[1].strip().isdigit():
            out[int(parts[1])] = parts[0]
    return out


def launch(self, *args, **kw):
    r = _orig_launch(self, *args, **kw)
    sys.stderr.write(f"--- launch {args} rc={r.returncode} ---\n")
    sys.stderr.write(r.stdout)
    sys.stderr.write(r.stderr)
    sys.stderr.flush()
    child = Path(self.tmp.name) / "wd-child.pid"
    if args and args[0] == "T-001" and child.exists():
        pid = int(child.read_text())
        nm = names()
        tab = run_task._proc_table()
        a = self.attempt()
        sys.stderr.write(
            f"T350: worker_pid={a.get('pid')}({nm.get(a.get('pid'), '?')}) "
            f"child_pid={pid}({nm.get(pid, '?')}) child_alive={run_task.alive(pid)} "
            f"child_ppid={tab.get(pid)} managed={run_task.read_managed(a.get('pid'))}\n")
        full = run_task._proc_table()
        chain, cur = [], pid
        while cur in full and len(chain) < 8:
            ppid = full[cur][0]
            chain.append((cur, nm.get(cur, '?'), ppid, nm.get(ppid, 'DEAD'), run_task.alive(ppid)))
            cur = ppid
        sys.stderr.write(f"T350: survivor_chain(child->root)={chain}\n")
        sys.stderr.flush()
    return r


T.WorkerWatchdogTests.launch = launch

suite = unittest.TestLoader().loadTestsFromName(
    "WorkerWatchdogTests.test_watchdog_enforces_the_persisted_deadline_and_releases_the_lease",
    module=T)
result = unittest.TextTestRunner(stream=sys.stderr, verbosity=2).run(suite)
sys.exit(0 if result.wasSuccessful() else 1)
