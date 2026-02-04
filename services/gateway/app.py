from fastapi import FastAPI
import requests
import os

app = FastAPI()

FETCH_URL = os.environ.get("FETCHER_URL", "http://fetcher:8001/fetch")
PROCESS_URL = os.environ.get("PROCESSOR_URL", "http://processor:8002/process")
TRAIN_URL = os.environ.get("TRAINER_URL", "http://trainer:8003/train")
RT_URL = os.environ.get("REALTIME_URL", "http://realtime:8004/run")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/fetch")
def fetch(minutes: int = None):
    params = {}
    if minutes:
        params["minutes"] = minutes
    r = requests.post(FETCH_URL, params=params, timeout=10)
    return r.json()


@app.post("/process")
def process():
    r = requests.post(PROCESS_URL, timeout=10)
    return r.json()


@app.post("/train")
def train():
    r = requests.post(TRAIN_URL, timeout=300)
    return r.json()


@app.post("/run_realtime")
def run_realtime():
    r = requests.post(RT_URL, timeout=120)
    return r.json()
