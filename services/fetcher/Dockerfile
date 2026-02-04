FROM python:3.11-slim
WORKDIR /app
COPY ../.. /app
RUN pip install --no-cache-dir .
ENV DATA_DIR=/data
EXPOSE 8001
CMD ["uvicorn", "services.fetcher.app:app", "--host", "0.0.0.0", "--port", "8001"]
