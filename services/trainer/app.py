from fastapi import FastAPI
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import PlainTextResponse
import os
import subprocess

app = FastAPI()

TRAIN_COUNTER = Counter('fingrid_train_requests_total', 'Total train requests')


@app.get("/metrics")
def metrics():
    return PlainTextResponse(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/train")
def train():
    TRAIN_COUNTER.inc()
    # Run the existing training script in the repo
    workdir = os.environ.get("APP_DIR", "/app")
    cmd = ["python", "src/trainer.py"]
    proc = subprocess.Popen(cmd, cwd=workdir, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    stdout, stderr = proc.communicate()
    return {
        "returncode": proc.returncode,
        "stdout": stdout.decode("utf-8", errors="replace"),
        "stderr": stderr.decode("utf-8", errors="replace"),
    }


@app.get("/health")
def health():
    return {"status": "ok"}
