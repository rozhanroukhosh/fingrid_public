FROM python:3.11-slim
WORKDIR /app
COPY ../.. /app

RUN pip install --no-cache-dir .
ENV DATA_DIR=/real_time_data
EXPOSE 8004
CMD ["uvicorn", "services.realtime.app:app", "--host", "0.0.0.0", "--port", "8004"]
