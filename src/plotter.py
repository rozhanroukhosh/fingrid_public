from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


class Plotter:
    def __init__(self, df: pd.DataFrame, output_dir: str = "data/plots"):
        self.df = df.copy()
        self.output_dir = Path(output_dir)

        # Ensure datetime
        self.df["startTime"] = pd.to_datetime(self.df["startTime"])

        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _save(self, path, title=None, xlabel=None, ylabel=None):
        if title:
            plt.title(title)
        if xlabel:
            plt.xlabel(xlabel)
        if ylabel:
            plt.ylabel(ylabel)

        full_path = self.output_dir / path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(full_path, dpi=150, bbox_inches="tight")
        plt.close()


    def plot_imbalance_price_timeseries(self):
        plt.figure(figsize=(12, 4))
        plt.plot(self.df["startTime"], self.df["imbalance_price"], linewidth=0.8)
        self._save(
            "time_series/imbalance_price.png",
            title="Imbalance Price Over Time",
            xlabel="Time",
            ylabel="EUR/MWh",
        )

    def plot_wind_timeseries(self):
        plt.figure(figsize=(12, 4))
        plt.plot(self.df["startTime"], self.df["wind_mwh"], linewidth=0.8)
        self._save(
            "time_series/wind_power.png",
            title="Wind Power Production Over Time",
            xlabel="Time",
            ylabel="MWh",
        )

    def plot_wind_vs_price(self):
        plt.figure(figsize=(6, 6))
        plt.scatter(
            self.df["wind_mwh"],
            self.df["imbalance_price"],
            alpha=0.3,
            s=10,
        )
        self._save(
            "relationships/wind_vs_imbalance.png",
            title="Wind Power vs Imbalance Price",
            xlabel="Wind MWh",
            ylabel="EUR/MWh",
        )

    def plot_mfrr_vs_price(self):
        plt.figure(figsize=(6, 6))
        plt.scatter(
            self.df["mfrr_sum_mwh"],
            self.df["imbalance_price"],
            alpha=0.3,
            s=10,
        )
        self._save(
            "relationships/mfrr_vs_imbalance.png",
            title="mFRR Activation vs Imbalance Price",
            xlabel="Activated mFRR (MWh)",
            ylabel="EUR/MWh",
        )

    def plot_hourly_price(self):
        hourly = self.df.groupby("hour")["imbalance_price"].mean()

        plt.figure(figsize=(8, 4))
        plt.plot(hourly.index, hourly.values, marker="o")
        self._save(
            "calendar/hourly_price.png",
            title="Average Imbalance Price by Hour",
            xlabel="Hour of Day",
            ylabel="EUR/MWh",
        )

    def plot_weekend_vs_weekday(self):
        grouped = self.df.groupby("is_weekend")["imbalance_price"].mean()

        plt.figure(figsize=(5, 4))
        plt.bar(["Weekday", "Weekend"], grouped.values)
        self._save(
            "calendar/weekend_vs_weekday.png",
            title="Weekend vs Weekday Imbalance Price",
            ylabel="EUR/MWh",
        )

    def plot_price_vs_rolling_mean(self):
        plt.figure(figsize=(12, 4))
        plt.plot(
            self.df["startTime"],
            self.df["imbalance_price"],
            alpha=0.6,
            label="Price",
        )
        plt.plot(
            self.df["startTime"],
            self.df["imbalance_price_roll_mean_8"],
            label="Rolling Mean (8)",
        )
        plt.legend()
        self._save(
            "rolling/price_vs_rolling_mean.png",
            title="Imbalance Price vs Rolling Mean",
        )

    def plot_volatility_vs_price(self):
        plt.figure(figsize=(6, 6))
        plt.scatter(
            self.df["imbalance_price_roll_std_8"],
            self.df["imbalance_price"].abs(),
            alpha=0.3,
            s=10,
        )
        self._save(
            "rolling/volatility_vs_price.png",
            title="Rolling Volatility vs Absolute Price",
            xlabel="Rolling Std (8)",
            ylabel="|Imbalance Price|",
        )
    def plot_combined_timeseries(self):
        fig, axes = plt.subplots(3, 1, figsize=(14, 10), sharex=True)

        # Imbalance Price
        axes[0].plot(self.df["startTime"], self.df["imbalance_price"], color="red", linewidth=0.8)
        axes[0].set_ylabel("Imbalance Price (EUR/MWh)")
        axes[0].set_title("Imbalance Price Over Time")

        # mFRR
        axes[1].plot(self.df["startTime"], self.df["mfrr_sum_mwh"], color="blue", linewidth=0.8)
        axes[1].set_ylabel("mFRR Activation (MWh)")
        axes[1].set_title("mFRR Activation Over Time")

        # Wind
        axes[2].plot(self.df["startTime"], self.df["wind_mwh"], color="green", linewidth=0.8)
        axes[2].set_ylabel("Wind Power (MWh)")
        axes[2].set_title("Wind Power Over Time")
        axes[2].set_xlabel("Time")

        self._save("combined/imbalance_mfrr_wind.png")
    def plot_cyclic_effects_on_price(self):
        """Visualize how hour, day of week, and month (as sin/cos) affect imbalance price."""
        fig, axes = plt.subplots(3, 2, figsize=(12, 10))

        # Hour
        axes[0, 0].scatter(self.df["hour_sin"], self.df["imbalance_price"], alpha=0.3, s=10)
        axes[0, 0].set_title("Hour Sine vs Imbalance Price")
        axes[0, 0].set_xlabel("hour_sin")
        axes[0, 0].set_ylabel("EUR/MWh")

        axes[0, 1].scatter(self.df["hour_cos"], self.df["imbalance_price"], alpha=0.3, s=10)
        axes[0, 1].set_title("Hour Cosine vs Imbalance Price")
        axes[0, 1].set_xlabel("hour_cos")

        # Day of Week
        axes[1, 0].scatter(self.df["dow_sin"], self.df["imbalance_price"], alpha=0.3, s=10)
        axes[1, 0].set_title("Day of Week Sine vs Imbalance Price")
        axes[1, 0].set_xlabel("dow_sin")
        axes[1, 0].set_ylabel("EUR/MWh")

        axes[1, 1].scatter(self.df["dow_cos"], self.df["imbalance_price"], alpha=0.3, s=10)
        axes[1, 1].set_title("Day of Week Cosine vs Imbalance Price")
        axes[1, 1].set_xlabel("dow_cos")

        # Month
        axes[2, 0].scatter(self.df["month_sin"], self.df["imbalance_price"], alpha=0.3, s=10)
        axes[2, 0].set_title("Month Sine vs Imbalance Price")
        axes[2, 0].set_xlabel("month_sin")
        axes[2, 0].set_ylabel("EUR/MWh")

        axes[2, 1].scatter(self.df["month_cos"], self.df["imbalance_price"], alpha=0.3, s=10)
        axes[2, 1].set_title("Month Cosine vs Imbalance Price")
        axes[2, 1].set_xlabel("month_cos")

        plt.tight_layout()
        self._save("cyclic/cyclic_features_vs_price.png", title="Cyclic Features Effect on Imbalance Price")

    def run_all(self):
        self.plot_combined_timeseries()
        self.plot_imbalance_price_timeseries()
        self.plot_wind_timeseries()
        self.plot_wind_vs_price()
        self.plot_mfrr_vs_price()
        self.plot_hourly_price()
        self.plot_weekend_vs_weekday()
        self.plot_price_vs_rolling_mean()
        self.plot_volatility_vs_price()
        self.plot_cyclic_effects_on_price()



if __name__ == "__main__":
    df = pd.read_csv("data/final_table.csv", parse_dates=["startTime", "endTime"])
    plotter = Plotter(df)
    plotter.run_all()
    pass
