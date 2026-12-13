import asyncio
import os
import sqlite3
import time
from collections import deque
from contextlib import asynccontextmanager, closing, suppress
from datetime import datetime, timezone
from pathlib import Path

import httpx
import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from engine import GRAPH, rank
from detector import LatencyDetector

ROLE = os.getenv("ROLE", "monitor")
MODE = os.getenv("MODE", "embedded")
detector = LatencyDetector()
slow = False

PORT = int(os.getenv("PORT", "8000"))
DB = os.getenv("RESILIX_DB", "incidents.sqlite")
fault = None
automatic = False
window = deque(maxlen=60)
lock = asyncio.Lock()
latest = {}
client = None


def sql(query, args=()):
    with closing(sqlite3.connect(DB)) as db, db:
        db.row_factory = sqlite3.Row
        return [dict(row) for row in db.execute(query, args)]


def log(message):
    sql("INSERT INTO events VALUES (?,?)",
        (datetime.now(timezone.utc).isoformat(timespec="seconds"), message))


async def probe(name, injected="", delay=False):
    start = time.monotonic()
    try:
        url = "/shop/" + name
        if MODE == "compose":
            url = f"http://{name}:8000" + url
        elif MODE == "split":
            url = f"http://127.0.0.1:{18101 + list(GRAPH).index(name)}" + url
        response = await client.get(url, headers={"X-Fault": injected, "X-Slow": str(int(delay))})
        code = response.status_code
    except httpx.HTTPError:
        code = 0
    return dict(service=name, code=code, ms=round((time.monotonic()-start)*1000, 1))


async def monitor():
    global latest, fault
    active = None
    since = None
    attempts = 0
    good = 0
    count = 0
    while True:
        async with lock:
            rows = await asyncio.gather(*(probe(s, fault or "", slow) for s in GRAPH))
            failed = {r["service"] for r in rows if r["code"] != 200}
            candidates = rank(failed)
            window.append(rows[0]["ms"])
            if failed:
                good = 0
                root = candidates[0]["service"]
                if active is None:
                    active = root
                    since = time.monotonic()
                    count = 0
                    attempts = 0
                    log("Incident opened · suspected " + root + " · failing " + ", ".join(sorted(failed)))
                count += 1
                if (automatic and count >= 3 and not attempts and
                        root == active == fault and root in ("stock", "payment")):
                    attempts += 1
                    fault = None
                    log("Automatic recovery · cleared demo fault on " + root)
            elif active:
                good += 1
                if good >= 2:
                    log(f"Resolved · {active} · {time.monotonic()-since:.1f}s from detection · two healthy rounds")
                    active = None
                    count = 0
            latest = dict(model=detector.observe(rows), slow=slow, rows=rows, ranking=candidates, incident=active, rounds=count,
                          phase="Degraded" if failed else "Verifying" if active else "Healthy",
                          history=list(window), auto=automatic, fault=fault, timestamp=time.time())
        await asyncio.sleep(1)


@asynccontextmanager
async def lifespan(app):
    global client
    sql("CREATE TABLE IF NOT EXISTS events (utc TEXT, message TEXT)")
    log("Monitor started · new session")
    async with httpx.AsyncClient(base_url=f"http://127.0.0.1:{PORT}", trust_env=False,timeout=2) as client:
        async def run():
            await asyncio.sleep(.5)
            await monitor()
        if ROLE != "monitor":
            yield
            return
        task = asyncio.create_task(run())
        yield
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task


app = FastAPI(title="Resilix", version="0.2.0", lifespan=lifespan)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1","localhost", *GRAPH])


@app.get("/assets/{filename}")
def asset(filename: str):
    if filename not in ("react.js", "react-dom.js"):
        raise HTTPException(404)
    path = Path(__file__).with_name(filename)
    if not path.exists():
        return JSONResponse({}, 404)
    return FileResponse(path)


@app.get("/")
def dashboard():
    return FileResponse(Path(__file__).with_name("index.html"))


@app.get("/shop/{name}")
async def shop(name: str, request: Request):
    if name not in GRAPH or (ROLE != "monitor" and ROLE != name):
        raise HTTPException(404)
    injected = request.headers.get("x-fault", "")
    delay = request.headers.get("x-slow") == "1"
    if delay and name == "stock":
        await asyncio.sleep(.32)
    if name == injected:
        raise HTTPException(503, "Demo fault")
    deps = await asyncio.gather(*(probe(s, injected, delay) for s in GRAPH[name]))
    if any(d["code"] != 200 for d in deps):
        raise HTTPException(502, "Dependency unavailable")
    return {"ok": True}


@app.get("/state")
async def state():
    if not latest or time.time()-latest["timestamp"] > 6:
        return JSONResponse({"detail":"Waiting for fresh probes"}, 503)
    return dict(**latest, events=sql("SELECT * FROM events ORDER BY rowid DESC LIMIT 30"))


@app.post("/control/{action}")
async def control(action: str, request: Request):
    global fault, automatic, slow
    if request.headers.get("x-resilix") != "demo":
        raise HTTPException(403)
    async with lock:
        if action in ("stock", "payment"):
            if fault or latest.get("incident"):
                raise HTTPException(409, "Wait for resolution first")
            fault = action
        elif action in ("slow-on","slow-off"):
            slow = action == "slow-on"
        elif action == "clear":
            slow = False
            fault = None
        elif action in ("auto-on","auto-off"):
            automatic = action == "auto-on"
        else:
            raise HTTPException(400)
        log("Operator · " + action)
    return {"accepted": True}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0" if MODE == "compose" else "127.0.0.1", port=PORT, access_log=False)
