from pathlib import Path

import joblib
import numpy as np
import pandas as pd


class RandomForestInference:

    def __init__(
        self,
        model_path: str = "models/rf_imbalance.joblib",
        output_csv: str = "predictions.csv",
    ):
        self.model_path = Path(model_path)
        self.output_csv = Path(output_csv)
        self.model = None
        self.load_model()

    # ------------------------------

    def load_model(self):
        """Load the trained Random Forest model from disk."""
        if not self.model_path.exists():
            raise FileNotFoundError(f"Model checkpoint not found: {self.model_path}")
        self.model = joblib.load(self.model_path)
        print(f"Loaded model from {self.model_path}")

    # ------------------------------
    def built_data_from_history(
        self, history_df: pd.DataFrame, current_df, feature_columns: list[str]
    ) -> dict:

        if len(history_df) < 8:
            raise ValueError("Need at least 8 historical rows for rolling features")

        hist = history_df["imbalance_price"]

        features = {
            "imbalance_price_lag_1": hist.iloc[-1],
            "imbalance_price_lag_2": hist.iloc[-2],
            "imbalance_price_lag_4": hist.iloc[-4],
            "imbalance_price_roll_mean_4": hist.iloc[-4:].mean(),
            "imbalance_price_roll_std_4": hist.iloc[-4:].std(),
            "imbalance_price_roll_mean_8": hist.iloc[-8:].mean(),
            "imbalance_price_roll_std_8": hist.iloc[-8:].std(),
        }
        for col in current_df.index:
            features[col] = current_df[col]
        X = pd.DataFrame([features]).reindex(columns=feature_columns)
        X = X.fillna(0)

        return X

    def predict(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Make predictions using the loaded model for each row in the dataframe.
        Returns a DataFrame with timestamp and predicted imbalance price.
        """
        if self.model is None:
            raise ValueError("Model is not loaded.")

        timestamps = df["interval_start"].copy()
        X = df.drop(
            columns=[
                "startTime",
                "endTime",
                "imbalance_price",
                "interval_start",
            ],
            errors="ignore",
        )

        X = X.select_dtypes(include=[np.number])

        X.fillna(0, inplace=True)

        predictions = self.model.predict(X)
        result = pd.DataFrame(
            {"timestamp": timestamps, "predicted_imbalance_price": predictions}
        )

        self.save_predictions(result)

        return result


    def save_predictions(self, df: pd.DataFrame):
        if not self.output_csv.exists():
            df.to_csv(self.output_csv, index=False)
        else:
            df.to_csv(self.output_csv, mode="a", header=False, index=False)
        print(f"Saved predictions to {self.output_csv}")
