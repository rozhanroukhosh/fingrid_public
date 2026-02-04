from fastapi import FastAPI
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST, Gauge
from fastapi.responses import PlainTextResponse
import os
import sys
import threading
import pandas as pd

sys.path.append("/app/src")
from realtime_pipeline import RealTimeFingridPipeline

app = FastAPI()

RT_COUNTER = Counter('fingrid_realtime_requests_total', 'Total realtime requests')
PRED_GAUGE = Gauge('predicted_imbalance_price', 'Predicted imbalance price (latest)')


@app.get("/metrics")
def metrics():
    return PlainTextResponse(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/run")
def run_realtime():
    RT_COUNTER.inc()
    data_dir = os.environ.get("DATA_DIR", "/real_time_data")

    def _run():
        r = RealTimeFingridPipeline(data_dir=data_dir, model_path=os.path.join("models", "rf_model.joblib"))
        try:
            result = r.run()
            # result expected to be a pandas DataFrame with 'predicted_imbalance_price'
            if isinstance(result, pd.DataFrame) and 'predicted_imbalance_price' in result.columns:
                # set the latest value to Prometheus gauge
                latest = float(result['predicted_imbalance_price'].iloc[-1])
                PRED_GAUGE.set(latest)
                print('Set predicted_imbalance_price =', latest)
            else:
                print('Realtime run returned unexpected result:', type(result))
        except Exception as e:
            print('Realtime pipeline error:', str(e))

    threading.Thread(target=_run).start()
    return {"status": "started"}


@app.get("/health")
def health():
    return {"status": "ok"}
