"""T-350 job-object probe: shows that on this host _job_assign leaves no queryable job -
the observable behind 'job_active=None' in every instrumented kill_tree run. A spawned
process is already inside the harness's job (IsProcessInJob=1); AssignProcessToJobObject
returns success yet the named job does not persist after CloseHandle (OpenJobObjectW -> 0,
ERROR_FILE_NOT_FOUND), so _job_terminate later opens nothing.
"""
import ctypes
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / ".agentsflower" / "tools"))
import run_task  # noqa: E402

k = ctypes.windll.kernel32
res = ctypes.c_ulong(0)
k.IsProcessInJob(ctypes.c_void_p(-1), None, ctypes.byref(res))
print("host process in a job:", res.value)

p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
h = k.OpenProcess(0x0100 | 0x0001 | 0x0400, False, p.pid)
res2 = ctypes.c_ulong(0)
k.IsProcessInJob(h, None, ctypes.byref(res2))
print("spawned child in a job:", res2.value)
k.CloseHandle(h)

run_task._job_assign(p.pid)
j = k.OpenJobObjectW(0x0004, False, rf"Local\AgentFlow-Worker-{p.pid}")
print(r"OpenJobObjectW(Local\AgentFlow-Worker-<pid>) after _job_assign:", j,
      "err:", ctypes.GetLastError())
print("_job_active(pid):", run_task._job_active(p.pid))

# identical sequence by hand: assign reports success, named job still vanishes
p2 = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
job = k.CreateJobObjectW(None, r"Local\T350-probe-job")
h2 = k.OpenProcess(0x0100 | 0x0001, False, p2.pid)
print("manual AssignProcessToJobObject:", k.AssignProcessToJobObject(job, h2),
      "err:", ctypes.GetLastError())
k.CloseHandle(h2)
k.CloseHandle(job)
j2 = k.OpenJobObjectW(0x0004, False, r"Local\T350-probe-job")
print("manual named job after CloseHandle:", j2, "err:", ctypes.GetLastError())

# control: an unnamed job kept open does hold the member and TerminateJobObject works
p3 = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
job3 = k.CreateJobObjectW(None, None)
h3 = k.OpenProcess(0x0100 | 0x0001 | 0x0400, False, p3.pid)
k.AssignProcessToJobObject(job3, h3)
res3 = ctypes.c_ulong(0)
k.IsProcessInJob(h3, job3, ctypes.byref(res3))
print("control: p3 in unnamed job:", res3.value)
print("control: TerminateJobObject:", k.TerminateJobObject(job3, 0))
import time as _t
_t.sleep(0.5)
p3.poll()
print("control: p3 alive:", p3.poll() is None)
for x in (p, p2, p3):
    try:
        x.kill()
        x.wait(timeout=5)
    except Exception:
        pass
