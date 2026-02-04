import csv
import os
import shutil
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests
from dotenv import load_dotenv


class FingridDataFetcher:
    """
    Fetches Fingrid time-series data in chunks and appends to CSV files.
    """
    DATA_DELAY_HOURS = 3

    API_KEY = "086b3b669079426886fe8a3fe284f9ac"
    load_dotenv()  # reads .env into environment variables

    API_KEY = os.getenv("API_KEY")
    BASE_URL = "https://data.fingrid.fi/api/datasets"

    DATASETS = {
        "imbalance_price": {
            "id": 319,
            "api_column": "Tasepoikkeaman hinta",
            "csv_column": "imbalance_price",
        },
        "wind_power": {
            "id": 181,
            "api_column": "Tuulivoimatuotanto - reaaliaikatieto",
            "csv_column": "wind_mw",
        },
        "mfrr_activation": {
            "id": 342,
            "api_column": "Aktivoitu hetkellinen mFRR",
            "csv_column": "mfrr_mw",
        },
    }


    def __init__(
        self,
        output_dir: str = "data",
        chunk_days: int = 21,
        total_days: int = 90,
        max_retries: int = 5,
        sleep_seconds: float = 1.5,
    ):
        self.headers = {
            "x-api-key": self.API_KEY,
            "Accept": "application/json",
        }

        self.chunk_days = chunk_days
        self.total_days = total_days
        self.max_retries = max_retries
        self.sleep_seconds = sleep_seconds

        self.output_dir = Path(output_dir)
        if "real_time" in self.output_dir.name:
            if self.output_dir.exists():
                shutil.rmtree(self.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    def get_latest_available_time(self):
        return datetime.now(timezone.utc) - timedelta(hours=self.DATA_DELAY_HOURS)


    def _fetch_dataset_chunk(self, dataset_id, start_time, end_time):
        url = f"{self.BASE_URL}/{dataset_id}/data"

        params = {
            "startTime": start_time.isoformat().replace("+00:00", "Z"),
            "endTime": end_time.isoformat().replace("+00:00", "Z"),
            "pageSize": 20000,
            "oneRowPerTimePeriod": "true", 

        }

        for attempt in range(self.max_retries):
            response = requests.get(url, params=params, headers=self.headers)

            if response.status_code == 429:
                wait = self.sleep_seconds * (attempt + 1)
                print(f"429 received. Sleeping {wait:.1f}s...")
                time.sleep(wait)
                continue

            response.raise_for_status()
            return response.json().get("data", [])

        raise RuntimeError(f"Failed after {self.max_retries} retries (dataset {dataset_id})")

    # ------------------------------------------------------------------

    def _append_to_csv(self, dataset_name, value_column_api,value_column_csv, rows):
        """
        Append rows to CSV. Create file 
        """
        if not rows:
            return

        csv_path = self.output_dir / f"{dataset_name}.csv"
        file_exists = csv_path.exists()

        with open(csv_path, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=["startTime", "endTime", value_column_csv],
            )

            if not file_exists:
                writer.writeheader()

            for row in rows:
                writer.writerow({
                    "startTime": row["startTime"],
                    "endTime": row["endTime"],
                    value_column_csv: row[value_column_api],
                })

    # ------------------------------------------------------------------

    def fetch_last_days(self):
        end_time = datetime.now(timezone.utc)
        start_time = end_time - timedelta(days=self.total_days)

        for dataset_name, meta in self.DATASETS.items():
            dataset_id = meta["id"]
            value_column_api = meta["api_column"]
            value_column_csv = meta["csv_column"]

            print(f"\nFetching dataset: {dataset_name} ({dataset_id})")

            chunk_start = start_time

            while chunk_start < end_time:
                chunk_end = min(
                    chunk_start + timedelta(days=self.chunk_days),
                    end_time,
                )

                print(
                    f"  {dataset_name}: "
                    f"{chunk_start.isoformat()} → {chunk_end.isoformat()}"
                )

                rows = self._fetch_dataset_chunk(
                    dataset_id=dataset_id,
                    start_time=chunk_start,
                    end_time=chunk_end,
                )

                self._append_to_csv(
                    dataset_name=dataset_name,
                    rows=rows,
                    value_column_api=value_column_api,
                    value_column_csv=value_column_csv
                )

                chunk_start = chunk_end
                time.sleep(self.sleep_seconds)

            print(f"Finished {dataset_name}")

    def fetch_last_minutes(self, minutes: int = 15):

        end_time = self.get_latest_available_time()
        start_time = end_time - timedelta(minutes=minutes)

        for dataset_name, meta in self.DATASETS.items():
            dataset_id = meta["id"]
            value_column_api = meta["api_column"]
            value_column_csv = meta["csv_column"]

            print(
                f"Fetching last {minutes} minutes for {dataset_name}: "
                f"{start_time.isoformat()} → {end_time.isoformat()}"
            )

            rows = self._fetch_dataset_chunk(
                dataset_id=dataset_id,
                start_time=start_time,
                end_time=end_time,
            )

            self._append_to_csv(
                dataset_name=dataset_name,
                rows=rows,
                value_column_api=value_column_api,
                value_column_csv=value_column_csv,
            )

            time.sleep(self.sleep_seconds)

if __name__ == "__main__":
    fetcher = FingridDataFetcher(
        output_dir="data", 
        total_days=321,
        chunk_days=11,
    )
    fetcher.fetch_last_days()