FROM python:3.11-slim
WORKDIR /app
COPY ../.. /app

RUN pip install --no-cache-dir .
ENV SCHEDULE_INTERVAL_SECONDS=900
ENV REALTIME_URL=http://realtime:8004/run
CMD ["python", "services/realtime_scheduler/app.py"]
