# Resilix · Diagnosing cascading HTTP failures

When checkout fails, which service should you investigate first? Resilix probes five connected HTTP endpoints, ranks likely causes and checks whether recovery holds. You can reproduce the incident locally in under a minute once the app is running.

![Stock returns 503. Inventory, orders and checkout return 502. Payment stays healthy.](docs/incident.svg)

**Python 3.12 · FastAPI · HTTPX · SQLite · JavaScript**  
[Run the demo](#run-the-demo) · [Ranking algorithm](resilix/engine.py) · [Integration tests](resilix/test_resilix.py) · [MIT license](resilix/LICENSE)

## What happened during a local run?

Four endpoints failed together. The graph gave us a reason to investigate **Stock** first. Inventory reads Stock, Orders calls Inventory, and Checkout calls Orders. Payment also receives calls from Orders, but it stayed healthy.

![Healthy endpoint count fell from five to one, then returned to five. Resolution took 4.1 seconds from detection.](docs/recovery.svg)

The figures use saved responses from the running monitor. Inspect the raw data [before the fault](docs/healthy.json), [during the incident](docs/stock.json) and [after recovery](docs/resolved.json). The 4.1 seconds include verification in this single local experiment. Timing varies by machine and workload.

## Run the demo

From the repository root, open PowerShell with Python 3.12 installed.

```powershell
Set-Location resilix
py -3.12 -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt
.\\.venv\\Scripts\\python.exe app.py
```

Open the [dashboard](http://127.0.0.1:8000) or [interactive API documentation](http://127.0.0.1:8000/docs). See the [setup guide](resilix/README.md) for macOS and Linux commands, run from the inner resilix folder.

1. Wait for **Healthy** and enable **Automatic recovery**.
2. Click **Fail stock**. Watch the status cards change and check the probable cause.
3. Follow **Degraded → Verifying → Healthy**. The timeline records the action and resolution.
4. Disable automatic recovery and click **Fail payment**. Inventory and Stock should stay healthy. Click **Clear fault** and compare the two incidents.

**Try this observation:** Checkout can return an error faster than it returns a successful response. Compare latency with the HTTP code before drawing conclusions about performance.

## Why Stock ranks first

The [ranking function](resilix/engine.py) reverses the caller-to-dependency edges. Starting at each failed endpoint, it uses breadth-first search to count distinct failed callers reachable through other failed endpoints.

| Candidate | Failed callers it explains | Score |
|---|---|---:|
| Stock | Inventory, Orders, Checkout | 3 |
| Inventory | Orders, Checkout | 2 |
| Orders | Checkout | 1 |
| Checkout | None | 0 |

A visited set prevents repeated counting in cycles. With F failures, V endpoints and E dependencies, worst-case runtime is O(F × (V + E)). Ties follow alphabetical order. Independent faults can produce misleading rankings.

## How recovery works

The [monitor](resilix/app.py) probes endpoints concurrently, then waits one second before starting the next round. Ranking uses the observed failures and a predefined graph. The recovery policy separately checks the known injected fault.

- **Detection** opens one incident for consecutive failed rounds.
- **Recovery** can clear a simulated Stock or Payment fault once per incident after at least three failing rounds, provided the current leader matches the initial suspect and injected fault.
- **Verification** requires two consecutive healthy rounds. SQLite retains the event history across restarts. The dashboard shows the latest 30 entries.

## Verify the behavior

Stop the server with Ctrl+C and run the following from the inner resilix folder.

```powershell
.\\.venv\\Scripts\\python.exe -m unittest -v
```

Three graph tests cover cycles, healthy input and branch ranking. The fourth test launches the server on port 18764 and checks HTTP responses, automatic Stock recovery, manual Payment recovery and incident closure.

## Scope

This release models five HTTP endpoints inside one FastAPI process. Recovery clears a local test fault. It cannot restart external services. Keep the app on localhost because its controls lack user authentication.

The next engineering experiment is to move each endpoint into an independent container and compare graph rankings against distributed traces when two dependencies fail together.
