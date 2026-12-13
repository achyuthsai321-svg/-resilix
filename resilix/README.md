# Resilix runtime

See the [project homepage](../README.md) for screenshots, testing and Windows instructions. This folder contains the Python application. Use Python 3.12.

## macOS or Linux

From this directory

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest -v
.venv/bin/python split.py
```

Open http://127.0.0.1:8000. Use Ctrl+C to shut down. For a lighter single-process run, use app.py instead of split.py. Only run one mode at a time.

## HTTP API

- GET /state provides probe results, rankings, model status and timeline.
- GET /shop/checkout executes the demo dependency chain.
- POST /control/{action} requires the X-Resilix header with value demo. This is a browser request guard, not authentication. Actions include stock, payment, clear, auto-on, auto-off, slow-on and slow-off.
- GET /docs provides interactive API documentation.

The monitor sends scenario headers along its own probe tree. Independent requests do not inherit injected errors. No real payments or orders are created.
