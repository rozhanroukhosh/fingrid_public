from fastapi import FastAPI, Query
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import PlainTextResponse
import os
import sys
import threading

sys.path.append("/app/src")
from fingridDataFetcher import FingridDataFetcher

app = FastAPI()

FETCH_COUNTER = Counter('fingrid_fetch_requests_total', 'Total fetch requests')


@app.get("/metrics")
def metrics():
    return PlainTextResponse(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/fetch")
def fetch(minutes: int = Query(None, description="If provided, fetch last N minutes")):
    FETCH_COUNTER.inc()

    outdir = os.environ.get("DATA_DIR", "/data")
    fetcher = FingridDataFetcher(output_dir=outdir, total_days=321, chunk_days=11)

    def _run():
        if minutes:
            fetcher.fetch_last_minutes(minutes=minutes)
        else:
            fetcher.fetch_last_days()

    thread = threading.Thread(target=_run)
    thread.start()

    return {"status": "started", "output_dir": outdir, "minutes": minutes}


@app.get("/health")
def health():
    return {"status": "ok"}
