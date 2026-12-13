import os
import subprocess
import sys
import tempfile
import time
import unittest
import httpx
from engine import rank


class GraphTests(unittest.TestCase):
    def test_cycle(self):
        self.assertEqual(rank({"a","b"}, {"a":["b"],"b":["a"]}),
                         [{"service":"a","explains":1},{"service":"b","explains":1}])

    def test_healthy(self):
        self.assertEqual(rank(set()), [])

    def test_branch(self):
        self.assertEqual(rank({"checkout","orders","payment"})[0]["service"], "payment")


class LiveTests(unittest.TestCase):
    def test_incident_lifecycle(self):
        with tempfile.TemporaryDirectory() as folder, httpx.Client(
                base_url="http://127.0.0.1:18764", trust_env=False) as c:
            env = dict(os.environ, PORT="18764", RESILIX_DB=os.path.join(folder,"test.sqlite"))
            proc = subprocess.Popen([sys.executable,"app.py"], env=env)
            try:
                def wait(phase):
                    end = time.monotonic()+12
                    while time.monotonic() < end:
                        self.assertIsNone(proc.poll())
                        try:
                            r = c.get("/state")
                            if r.is_success and r.json()["phase"] == phase:
                                return r.json()
                        except httpx.ConnectError:
                            pass
                        time.sleep(.1)
                    self.fail("Timeout waiting for "+phase)

                def act(action):
                    c.post("/control/"+action,headers={"X-Resilix":"demo"}).raise_for_status()

                wait("Healthy")
                self.assertIn("Failure simulation",c.get("/").text)
                self.assertEqual(c.post("/control/stock").status_code,403)
                act("auto-on")
                act("stock")
                state = wait("Degraded")
                self.assertEqual(state["ranking"][0],dict(service="stock",explains=3))
                self.assertEqual([x["code"] for x in state["rows"]],[502,502,502,503,200])
                wait("Verifying")
                events = wait("Healthy")["events"]
                self.assertEqual(sum("Automatic recovery" in e["message"] for e in events),1)
                act("auto-off")
                act("payment")
                self.assertEqual(wait("Degraded")["ranking"][0]["service"],"payment")
                act("clear")
                wait("Verifying")
                events = wait("Healthy")["events"]
                self.assertEqual(sum("Resolved" in e["message"] for e in events),2)
            finally:
                proc.terminate()
                proc.wait(timeout=10)


class ModelTests(unittest.TestCase):
    def test_warmup(self):
        from detector import LatencyDetector
        model = LatencyDetector()
        self.assertEqual(model.observe([dict(code=503, ms=1)]), "HTTP failure")
        for i in range(12):
            model.observe([dict(code=200, ms=i+1)])
        self.assertEqual(len(model.samples), 12)
        self.assertEqual(model.observe([dict(code=200, ms=400)]), "Unusual latency")
