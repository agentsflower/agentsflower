"""T-350 mini-repro: deterministic form of the observed escape. A worker W spawns a mid-tree
process C; C spawns grandchild G and EXITS, so G leaves the parent chain before the kill.
kill_tree(W)'s snapshot can never name G (stale ppid), and with no job to catch it (this host:
_job_assign leaves no queryable job - see probe.txt 'job_active=None'), G survives.
Run from the worktree root: python .agentsflower/tasks/.runtime/T-350.evidence/mini_repro.py
"""
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / ".agentsflower" / "tools"))
import run_task  # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="t350-"))
gfile = tmp / "g.pid"
mid = tmp / "mid.py"
mid.write_text(
    "import subprocess, sys, time\n"
    f"g = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'])\n"
    f"open({str(gfile)!r}, 'w').write(str(g.pid))\n")

w = subprocess.Popen([sys.executable, "-c",
                      f"import subprocess, sys, time;"
                      f"subprocess.Popen([sys.executable, {str(mid)!r}]);time.sleep(60)"])
deadline = time.monotonic() + 15
while time.monotonic() < deadline and not gfile.exists():
    time.sleep(0.1)
g = int(gfile.read_text())
time.sleep(0.5)  # let C exit so G is orphaned before the snapshot
print(f"W={w.pid} G={g}")
print(f"pre-kill: G alive={run_task.alive(g)} G_in_descendants={g in run_task.descendants(w.pid)}")
print(f"pre-kill: managed_tree={run_task.managed_tree(w.pid)}")
print(f"pre-kill: job_active={run_task._job_active(w.pid)}")
run_task.kill_tree(w.pid)
time.sleep(0.5)
print(f"post-kill: W alive={run_task.alive(w.pid)} G alive={run_task.alive(g)}")
survived = run_task.alive(g)
if survived:
    subprocess.run(["taskkill", "/PID", str(g), "/F"], capture_output=True)
print("RESULT:", "ESCAPED - G survived kill_tree (absent from snapshot, no job)" if survived
      else "G died")
