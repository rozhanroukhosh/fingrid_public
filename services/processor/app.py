from fastapi import FastAPI
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import PlainTextResponse
import os
import sys
import threading

sys.path.append("/app/src")
from DataProcessor import FingridTimeSeriesProcessor

app = FastAPI()

PROC_COUNTER = Counter('fingrid_process_requests_total', 'Total process requests')


@app.get("/metrics")
def metrics():
    return PlainTextResponse(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/process")
def process():
    PROC_COUNTER.inc()
    data_dir = os.environ.get("DATA_DIR", "/data")
    imbalance = os.path.join(data_dir, "imbalance_price.csv")
    wind = os.path.join(data_dir, "wind_power.csv")
    mfrr = os.path.join(data_dir, "mfrr_activation.csv")
    output = os.path.join(data_dir, "final_table.csv")

    def _run():
        proc = FingridTimeSeriesProcessor(
            imbalance_csv=imbalance,
            wind_csv=wind,
            mfrr_csv=mfrr,
            output_csv=output,
        )
        proc.run()

    threading.Thread(target=_run).start()
    return {"status": "started", "output": output}


@app.get("/health")
def health():
    return {"status": "ok"}
