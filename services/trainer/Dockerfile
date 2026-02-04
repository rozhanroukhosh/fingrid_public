FROM python:3.11-slim
WORKDIR /app
COPY ../.. /app
RUN pip install --no-cache-dir .
ENV APP_DIR=/app
EXPOSE 8003
CMD ["uvicorn", "services.trainer.app:app", "--host", "0.0.0.0", "--port", "8003"]
