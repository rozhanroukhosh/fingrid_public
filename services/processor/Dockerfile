FROM python:3.11-slim
WORKDIR /app
COPY ../.. /app

RUN pip install --no-cache-dir .
ENV DATA_DIR=/data
EXPOSE 8002
CMD ["uvicorn", "services.processor.app:app", "--host", "0.0.0.0", "--port", "8002"]
