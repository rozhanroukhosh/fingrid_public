
import os
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from dotenv import load_dotenv
from sklearn.preprocessing import MinMaxScaler

warnings.filterwarnings('ignore')

class FingridTimeSeriesProcessor:
    load_dotenv() 

    API_KEY = os.getenv("API_KEY")
    BASE_URL = "https://data.fingrid.fi/api/datasets"
    def __init__(
        self,
        imbalance_csv: str,
        wind_csv: str,
        mfrr_csv: str,
        output_csv: str = "final_table.csv",
        lags: list[int] = [1, 2, 4], 
    ):
        self.imbalance_csv = Path(imbalance_csv)
        self.wind_csv = Path(wind_csv)
        self.mfrr_csv = Path(mfrr_csv)
        self.output_csv = Path(output_csv)
        self.lags = lags

    @staticmethod
    def _load_csv(path: Path) -> pd.DataFrame:
        df = pd.read_csv(path, parse_dates=["startTime", "endTime"])
        df = df.sort_values("startTime").reset_index(drop=True)
        return df

    def load_data(self, imbalance_data=True):
        if imbalance_data:
            self.imb = self._load_csv(self.imbalance_csv)
        self.wind = self._load_csv(self.wind_csv)
        self.mfrr = self._load_csv(self.mfrr_csv)


    def aggregate_wind(self) -> pd.DataFrame:
        wind_agg = (
            self.wind
            .groupby(
                pd.Grouper(
                    key="startTime",
                    freq="15min"
                )
            )["wind_mw"]
            .mean()
            .reset_index()
            .rename(columns={"startTime": "interval_start"})
        )
        wind_agg["wind_mwh"] = wind_agg["wind_mw"] * 0.25
        wind_agg = wind_agg.drop(columns=["wind_mw"])
        return wind_agg

    def aggregate_mfrr(self) -> pd.DataFrame:
        mfrr_agg = (
            self.mfrr
            .assign(interval_start=lambda df: df["startTime"].dt.floor("15min"))
            .groupby("interval_start")
            .agg(
                mfrr_event_count=("mfrr_mw", "count"),
                mfrr_sum_mw=("mfrr_mw", "sum"),
                mfrr_max_abs_mw=("mfrr_mw", lambda x: x.abs().max()),
            )
            .reset_index()
        )
        mfrr_agg["mfrr_sum_mwh"] = mfrr_agg["mfrr_sum_mw"] * 0.25
        mfrr_agg["mfrr_max_abs_mwh"] = mfrr_agg["mfrr_max_abs_mw"] * 0.25

        mfrr_agg = mfrr_agg.drop(
            columns=["mfrr_sum_mw", "mfrr_max_abs_mw"]
        )
        return mfrr_agg
    
    def add_time_features(self, df: pd.DataFrame) -> pd.DataFrame:
        df['hour'] = df['startTime'].dt.hour
        df['day_of_week'] = df['startTime'].dt.dayofweek
        df['month'] = df['startTime'].dt.month

        df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)

        df['is_peak_hour'] = (
            ((df['hour'] >= 7) & (df['hour'] <= 10)) |
            ((df['hour'] >= 17) & (df['hour'] <= 21))
        ).astype(int)
        df["hour_sin"] = np.sin(2 * np.pi * df["hour"] / 24)
        df["hour_cos"] = np.cos(2 * np.pi * df["hour"] / 24)

        df["dow_sin"] = np.sin(2 * np.pi * df["day_of_week"] / 7)
        df["dow_cos"] = np.cos(2 * np.pi * df["day_of_week"] / 7)
        df["month_sin"] = np.sin(2 * np.pi * (df["month"] - 1) / 12)
        df["month_cos"] = np.cos(2 * np.pi * (df["month"] - 1) / 12)
        return df
    
    def add_rolling_features(self, df: pd.DataFrame, imbalance_data=True) -> pd.DataFrame:
        df = df.sort_values("interval_start")

        rolling_config = {
            "imbalance_price": [4, 8],  
            "wind_mwh": [4, 8],
            "mfrr_sum_mwh": [4],
        }
        if not imbalance_data: 
           del rolling_config["imbalance_price"]


        for col, windows in rolling_config.items():
            for w in windows:
                df[f"{col}_roll_mean_{w}"] = (
                    df[col].rolling(w).mean().shift(1)
                )
                df[f"{col}_roll_std_{w}"] = (
                    df[col].rolling(w).std().shift(1)
                )

        return df
    
    def add_lag_features(self, df: pd.DataFrame, imbalance_data=True) -> pd.DataFrame:
        """
        Add lag features for selected columns.
        """
        df = df.sort_values("interval_start")
        lag_columns = [
            "imbalance_price",
            "wind_mwh",
            "mfrr_sum_mwh",
            "mfrr_activated",
            ]
        if not imbalance_data: 
            lag_columns.remove("imbalance_price")

        for col in lag_columns:
            for lag in self.lags:
                df[f"{col}_lag_{lag}"] = df[col].shift(lag)

        return df
    
    def normalize_data(self, df:pd.DataFrame) -> pd.DataFrame:
        timestamp_cols = ["startTime", "endTime", "interval_start"]

        binary_categorical_cols = [
            "is_weekend",
            "is_peak_hour",
            "mfrr_activated",
            "mfrr_activated_lag_1",
            "mfrr_activated_lag_2",
            "mfrr_activated_lag_4",
            "mfrr_event_count",
            "hour",
            "day_of_week",
            "month",
        ]

        target_col = ["imbalance_price"]

        cols_to_skip = set(timestamp_cols + binary_categorical_cols  + target_col)
        numeric_cols = [col for col in df.columns if col not in cols_to_skip]

        print(f"Scaling {len(numeric_cols)} features:")
        for col in numeric_cols:
            print(f"  - {col}")
        scaler = MinMaxScaler()  
        df[numeric_cols] = scaler.fit_transform(df[numeric_cols])
        return df

    def build_table(self, imbalance_data=True) -> pd.DataFrame:


        wind_agg = self.aggregate_wind()
        mfrr_agg = self.aggregate_mfrr()
        if imbalance_data: 
            self.imb["interval_start"] = self.imb["startTime"]
            df = (
                self.imb
                .merge(wind_agg, on="interval_start", how="left")
                .merge(mfrr_agg, on="interval_start", how="left")
            )
        else: 
             wind_agg["startTime"] = wind_agg["interval_start"]
             df = (
                wind_agg
                .merge(mfrr_agg, on="interval_start", how="left")
            )

        df["wind_mwh"] = df["wind_mwh"].interpolate(limit=2)


        mfrr_cols = [
            "mfrr_event_count",
            "mfrr_sum_mwh",
            "mfrr_max_abs_mwh",
        ]
        df[mfrr_cols] = df[mfrr_cols].fillna(0)

        df["mfrr_activated"] = (df["mfrr_event_count"] > 0).astype(int)
        df = self.add_lag_features(df,imbalance_data)
        df = self.add_rolling_features(df,imbalance_data)
        df = self.add_time_features(df)

        return df
  
    def run(self) -> pd.DataFrame:
        self.load_data()
        df = self.build_table()
        df.to_csv(self.output_csv, index=False)
        return df
    
    def run_real_time(self, imbalance_data=False) -> pd.DataFrame:
        self.load_data(imbalance_data)
        df = self.build_table(imbalance_data)
        return df



if __name__ == "__main__":
    processor = FingridTimeSeriesProcessor(
        imbalance_csv="data/imbalance_price.csv",
        wind_csv="data/wind_power.csv",
        mfrr_csv="data/mfrr_activation.csv",
        output_csv="data/final_table.csv",
    )

    df = processor.run()
    print(df.head())
