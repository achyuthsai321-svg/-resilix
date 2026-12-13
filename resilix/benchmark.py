"""Measure checkout over loopback with one shared HTTP client."""
import asyncio
import json
import math
import time
import httpx


async def run():
    async with httpx.AsyncClient(base_url="http://127.0.0.1:8000",trust_env=False) as client:
        async def request():
            start = time.perf_counter()
            result = await client.get("/shop/checkout")
            return result.status_code, (time.perf_counter()-start)*1000

        start = time.perf_counter()
        results = []
        for _ in range(20):
            results.extend(await asyncio.gather(*(request() for _ in range(5))))
        elapsed = time.perf_counter()-start
        times = sorted(t for _, t in results)
        print(json.dumps(dict(requests=len(times),concurrency=5,
              success=sum(code==200 for code,_ in results),
              seconds=round(elapsed,3),rps=round(len(times)/elapsed,2),
              p50_ms=round(times[49],2), p95_ms=round(times[94],2)),indent=2))

if __name__ == "__main__":
    asyncio.run(run())
