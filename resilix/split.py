"""Run the same service topology on loopback without Docker."""
import os
import subprocess
import sys
import time
from engine import GRAPH

processes = []
try:
    for port, role in [*enumerate(GRAPH,18101), (8000,"monitor")]:
        env = dict(os.environ, PORT=str(port), ROLE=role, MODE="split",
                   OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
        if role != "monitor":
            env["RESILIX_DB"] = role+".sqlite"
        processes.append(subprocess.Popen([sys.executable, "app.py"], env=env))
    while all(p.poll() is None for p in processes):
        time.sleep(.5)
    raise RuntimeError("A service stopped. Check for occupied ports.")
except KeyboardInterrupt:
    pass
finally:
    for p in processes:
        if p.poll() is None:
            p.terminate()
    for p in processes:
        p.wait()
