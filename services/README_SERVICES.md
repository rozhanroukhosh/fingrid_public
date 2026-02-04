
Services:
- `gateway`: API gateway that forwards calls to each service (port 8000)
- `fetcher`: runs `FingridDataFetcher` and writes CSVs to shared `/data` (port 8001)
- `processor`: runs `FingridTimeSeriesProcessor` and writes `final_table.csv` to `/data` (port 8002)
- `trainer`: runs `src/trainer.py` to train RF and save outputs to `/data` (port 8003)
- `realtime`: runs `realtime_pipeline` (port 8004)


Data persistence:
- All services mount the same host directory into `/data`. Configure host path via `.env` `HOST_DATA_DIR` (defaults to `~/fingrid_data`).


```bash
docker-compose up --build -d
```

3. Trigger pipeline examples:

```bash
# fetch latest data (background)
curl -X POST "http://localhost:8000/fetch?minutes=240"

# process data
curl -X POST "http://localhost:8000/process"

# start training (runs src/trainer.py)
curl -X POST "http://localhost:8000/train"

# run realtime pipeline
curl -X POST "http://localhost:8000/run_realtime"
```

Monitoring:
- Prometheus UI: http://localhost:9090
- Grafana UI: http://localhost:3000 