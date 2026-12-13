# Resilix · Incident lab

**Checkout fails, but payments still work. Which service should you inspect first?** Resilix follows the failing calls back to Stock, ranks likely causes and checks that the application stays healthy after recovery.

![Live dashboard capture showing healthy services, a cascading stock failure and recovery](docs/demo.gif)

[Full dashboard](docs/overview.jpg) · [Incident view](docs/failure.jpg) · [Recovery](docs/restored.jpg) · [Latency anomaly](docs/delay.jpg) · [Raw probe data](docs/states.json)

**v0.2.0 candidate** · Python 3.12 · FastAPI · React 18 in Docker · SQLite · scikit-learn

## Try it in one minute

For a guided replay, download the repository, extract it and open [docs/demo.html](docs/demo.html) in a browser. Select **Stock failure**, click any service to see its response time, then switch to **Recovery check** and **Resolved**. The replay uses six recorded snapshots. Run the backend below to generate new requests.

### Windows · six local processes

In PowerShell from the repository root

```powershell
Set-Location resilix
py -3.12 -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt
.\\.venv\\Scripts\\python.exe -m unittest -v
.\\.venv\\Scripts\\python.exe split.py
```

Open [the dashboard](http://127.0.0.1:8000) or [API docs](http://127.0.0.1:8000/docs). The monitor uses port 8000 and the services use ports 18101–18105. Press Ctrl+C to stop. For a lightweight single-process demo, run app.py instead. [Linux and macOS instructions](resilix/README.md)

### Docker Compose

From the repository root run `docker compose up --build`. Stop with `docker compose down`. The [Compose file](compose.yaml) runs five separate service containers and a monitor with a persistent SQLite volume. Only the monitor publishes a host port, bound to loopback. The image bundles React and ReactDOM. Local Python and recorded replay modes use the same component layout with a native DOM fallback. The screenshots show that fallback. [Private VM deployment guide](docs/DEPLOY.md)

## Follow a failure

![Dependency diagram showing a stock failure and three affected callers](docs/incident.svg)

1. With all services healthy, choose **Fail stock**. Stock returns 503 on the injected requests. Inventory, Orders and Checkout return 502. Payment stays at 200.
2. Select the Stock node and compare it with Payment. The [ranking function](resilix/engine.py) follows reverse dependencies through failed callers. Stock explains three other failures, Inventory two, Orders one and Checkout zero.
3. Enable auto recovery. Once at least three rounds have failed, the leading suspect must agree with the initial suspect and the injected fault. The monitor clears the fault once and waits for two healthy rounds.
4. Turn off auto recovery and choose **Fail payment**. Only Orders and Checkout fail alongside Payment. Use **Clear fault** to recover.

In the recorded stock run the monitor measured **5.1 seconds** from detection through verification, including time before automation was enabled. The GIF condenses three screenshots. The ranking is a heuristic. A visited set handles cycles, equal scores sort alphabetically and unrelated faults can be grouped incorrectly. For F failed nodes, V nodes and E edges, worst-case ranking cost is O(F × (V + E)).

## Detect a slow service that still returns 200

![Stock delay experiment showing the model and response time chart](docs/delay.jpg)

Wait for 12 successful probe rounds before choosing **Delay stock**. The monitor adds 320 ms to the Stock probe path. The [Isolation Forest](resilix/detector.py) evaluates five latency measurements together. In the captured experiment it flagged unusual latency while all five services returned 200. Hover over a bar for an individual checkout measurement. The displayed p95 covers up to 60 rounds.

This small baseline can flag ordinary variation. An earlier healthy sample also triggered the detector. The model is advisory, retrains on restart and cannot authorize recovery.

## Measured performance

| Local experiment | Result |
|---|---:|
| Successful checkout responses | 100 / 100 |
| Concurrent requests per batch | 5 |
| Throughput | 255.76 requests/s |
| Median latency | 10.80 ms |
| 95th percentile | 67.54 ms |

[Raw results](docs/benchmark.json) · [Benchmark source](resilix/benchmark.py)

One Linux loopback run using Python 3.12, six processes and a shared HTTPX client. The client sent 20 batches of five requests to the monitor's checkout route, which calls the independent Orders service. The 0.391 second sample provides a reproducible smoke test. It cannot establish sustained capacity or cloud performance. With split.py running, open another terminal in the inner resilix folder and run `.\\.venv\\Scripts\\python.exe benchmark.py`.

## What the tests cover

[Five tests](resilix/test_resilix.py) check cycles, healthy input, branch ranking, the HTTP incident lifecycle and model calibration. The HTTP test covers automatic Stock recovery and manual Payment recovery in embedded mode. The recorded six-process experiment separately exercised both failure paths and the delay control.

## Boundaries

Keep this lab private. The controls lack user authentication. Faults travel as headers on synthetic requests. Recovery removes the injected condition and never restarts real infrastructure. The monitor samples concurrently, sleeps one second after each round and persists incident events in SQLite. [MIT license](resilix/LICENSE)
