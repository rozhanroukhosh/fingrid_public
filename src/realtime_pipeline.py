from datetime import timedelta

import numpy as np
import pandas as pd

from DataProcessor import FingridTimeSeriesProcessor
from fingridDataFetcher import FingridDataFetcher
from RFInference import RandomForestInference


class RealTimeFingridPipeline:

    def __init__(
        self,
        data_dir: str = "real_time_data",
        history_hours: int = 2,
        model_path: str = "models/rf_model.joblib",
    ):
        self.history_hours = history_hours
        self.data_dir = data_dir
        self.fetcher = FingridDataFetcher(
            output_dir=self.data_dir,
            total_days=1,
            chunk_days=1,
        )

        self.processor = FingridTimeSeriesProcessor(
            imbalance_csv=f"{self.data_dir}/imbalance_price.csv",
            wind_csv=f"{self.data_dir}/wind_power.csv",
            mfrr_csv=f"{self.data_dir}/mfrr_activation.csv",
            output_csv=f"{self.data_dir}/final_table.csv",
        )
        self.inference = RandomForestInference(model_path=model_path)
        self.inference.load_model()
        self.model = self.inference.model

    # ----------------------------------------------------

    def fetch_realtime_data(self):
        print("Fetching real-time Fingrid data...")
        self.fetcher.fetch_last_minutes(minutes=240)

    def build_features(self) -> pd.DataFrame:

        self.processor
        df = self.processor.run()
        current_data = self.processor.run_real_time().iloc[-1]

        # keep only recent history (needed for lags/rolling)
        cutoff = df["interval_start"].max() - timedelta(hours=self.history_hours)
        df = df[df["interval_start"] >= cutoff]

        return df.sort_values("interval_start"), current_data

    # ----------------------------------------------------

    def get_latest_features(self) -> pd.DataFrame:
        self.fetch_realtime_data()
        df, current_data = self.build_features()
        return df, current_data

    def run(self):
        history_df, current_data = self.get_latest_features()
        prediction_df = self.inference.built_data_from_history(
            history_df, current_data, history_df.columns
        )
        prediction = self.inference.predict(prediction_df)

        return prediction


if __name__ == "__main__":
    RLFP = RealTimeFingridPipeline()
    RLFP.run()
