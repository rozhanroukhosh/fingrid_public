import os
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)
from sklearn.model_selection import train_test_split


class RandomForestTrainer:
    def __init__(
        self,
        df: pd.DataFrame,
        target: str = "imbalance_price",
        output_dir: str = "model_outputs",
        model_path:str ="model.joblib",
        test_size: float = 0.2,
        random_state: int = 42,
    ):
        self.df = df.sort_values("startTime").reset_index(drop=True)
        self.target = target
        self.test_size = test_size
        self.random_state = random_state

        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.model_path = Path("models") / model_path
        self.model = None

    def train(self, feature_columns):
        X = self.df[feature_columns]
        y = self.df[self.target]

        X_train, X_val, y_train, y_val = train_test_split(
            X,
            y,
            test_size=self.test_size,
            shuffle=False,   
        )

        self.model = RandomForestRegressor(
            n_estimators=300,
            min_samples_leaf=20,
            n_jobs=-1,
            random_state=self.random_state,
        )

        self.model.fit(X_train, y_train)
        y_pred = self.model.predict(X_val)

        metrics = {
            "mae": mean_absolute_error(y_val, y_pred),
            "mse": mean_squared_error(y_val, y_pred),
            "rmse":np.sqrt(mean_squared_error(y_val, y_pred)),
            "r2": r2_score(y_val, y_pred),
        }

        self._save_metrics(metrics)
        self._save_predictions(y_val, y_pred)

        return metrics

    def _save_metrics(self, metrics):
        pd.DataFrame([metrics]).to_csv(
            self.output_dir / "metrics.csv",
            index=False,
        )

    def _save_predictions(self, y_true, y_pred):
        pd.DataFrame({
            "y_true": y_true.values,
            "y_pred": y_pred,
        }).to_csv(
            self.output_dir / "predictions.csv",
            index=False,
        )

    def plot_feature_importance(self, feature_columns, top_n=20):
        importances = self.model.feature_importances_

        fi = (
            pd.DataFrame({
                "feature": feature_columns,
                "importance": importances,
            })
            .sort_values("importance", ascending=False)
            .head(top_n)
        )

        plt.figure(figsize=(8, 6))
        plt.barh(fi["feature"][::-1], fi["importance"][::-1])
        plt.xlabel("Importance")
        plt.title("Random Forest Feature Importance")

        plt.savefig(
            self.output_dir / "feature_importance.png",
            dpi=150,
            bbox_inches="tight",
        )
        plt.close()

        fi.to_csv(
            self.output_dir / "feature_importance.csv",
            index=False,
        )

        return fi
    def save_model(self):
        os.makedirs(os.path.dirname(self.model_path) or ".", exist_ok=True)
        joblib.dump(self.model, self.model_path)

    def load_model(self):
        self.model = joblib.load(self.model_path)
        print(f"Model loaded from {self.model_path}")

    def predict(self, df):
        X = df.drop(columns=["imbalance_price", "startTime", "endTime", "interval_start"], errors='ignore')
        return self.model.predict(X)
