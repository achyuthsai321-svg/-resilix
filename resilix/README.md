# Resilix · v0.1.0

A local reliability lab for investigating cascading HTTP failures. Start the app, break one dependency and see which callers fail. Compare manual and automatic recovery using a persistent incident timeline.

## Run on Windows

Install Python 3.12 and Git for Windows. Extract the archive, open the folder containing app.py in VS Code and open a PowerShell terminal. Run each line separately.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe app.py
```

On macOS or Linux use Python 3.12 with these commands.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest -v
.venv/bin/python app.py
```

Open http://127.0.0.1:8000 in a modern browser. API reference at http://127.0.0.1:8000/docs. Stop with Ctrl+C. For later runs only repeat the app.py command. If the port is occupied, set `$env:PORT="8010"` before launching in PowerShell and open port 8010. The integration test uses port 18764.

## 90-second demonstration

1. Wait for Healthy. All five probes should show HTTP 200. The chart measures checkout response time, including failed responses.
2. Enable automatic recovery. Click **Fail stock**. Stock returns 503. Inventory, orders and checkout return 502. Payment remains 200.
3. Resilix ranks stock first because it explains three other failing endpoints. The simulator clears its injected fault after three failed rounds when the leading candidate matches the injected fault and initial suspect.
4. Watch Degraded → Verifying → Healthy. Two consecutive healthy rounds close the incident. The timeline shows elapsed time from detection, including verification.
5. Disable automatic recovery, click **Fail payment** and let it run for several seconds. Payment should explain two failing callers. Click **Clear fault** and wait for resolution. Refresh to see the timeline persist.

## Architecture

```mermaid
graph TD
  Checkout --> Orders
  Orders --> Inventory
  Orders --> Payment
  Inventory --> Stock
```

- app.py hosts five simulated services in one FastAPI process. Each calls its dependencies over loopback HTTP. The monitor concurrently probes every endpoint, then sleeps one second. A slow round lengthens the sampling interval.
- engine.py builds reverse edges and runs breadth-first search from each failed node through failed callers. With F failures, worst-case time is O(F × (V + E)). A visited set handles cycles. Ties use alphabetical order. The algorithm sees status codes and topology, never the injection flag.
- One incident groups consecutive failed rounds. The recovery policy can clear only the demo fault, once per incident. A local SQLite database records actions and transitions. The dashboard polls /state and displays the latest 30 entries. Restarting resets active state and latency history.
- test_resilix.py checks a cycle, an empty failure set, a branch and a live two-incident workflow. GitHub Actions repeats these tests on pushes and pull requests.

## Scope and next experiments

Run only on a trusted local machine with python app.py. The custom request header is not user authentication. Do not expose this demo publicly or attach real infrastructure credentials. There is no real database outage, external restart, ML model, independent service deployment or uptime guarantee. The graph is predefined. Multiple unrelated failures could be grouped incorrectly.

For a second release, split services into separate containers, collect OpenTelemetry spans, and test concurrent faults. Compare ranking accuracy against a baseline across labelled scenarios before claiming a performance improvement.

## Interview notes

Why did checkout fail? Follow 502 responses downstream to the 503 at stock. Why verify twice? One successful sample can be transient. Why use a graph? A caller can be unhealthy even when its own code is working. What does the ranking miss? It cannot prove causality, especially with missing edges or simultaneous faults.

Suggested résumé bullet after running and understanding the demo

> Built a Python/FastAPI reliability lab that probes five HTTP endpoints, ranks likely failure sources with reverse BFS, and verifies recovery through consecutive health checks with SQLite incident logging.

See [PUBLISH.md](PUBLISH.md) for the GitHub workflow.
