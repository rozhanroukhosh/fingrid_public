import pandas as pd
from RFTrainer import RandomForestTrainer


df = pd.read_csv("data/final_table.csv", parse_dates=["startTime", "endTime"])

feature_columns =[
    "wind_mwh",
    "mfrr_event_count",
    "mfrr_sum_mwh",
    "mfrr_max_abs_mwh",
    "mfrr_activated",
    "imbalance_price_lag_1",
    "imbalance_price_lag_2",
    "imbalance_price_lag_4",
    "wind_mwh_lag_1",
    "wind_mwh_lag_2",
    "wind_mwh_lag_4",
    "mfrr_sum_mwh_lag_1",
    "mfrr_sum_mwh_lag_2",
    "mfrr_sum_mwh_lag_4",
    "mfrr_activated_lag_1",
    "mfrr_activated_lag_2",
    "mfrr_activated_lag_4",
    "imbalance_price_roll_mean_4",
    "imbalance_price_roll_std_4",
    "imbalance_price_roll_mean_8",
    "imbalance_price_roll_std_8",
    "wind_mwh_roll_mean_4",
    "wind_mwh_roll_std_4",
    "wind_mwh_roll_mean_8",
    "wind_mwh_roll_std_8",
    "mfrr_sum_mwh_roll_mean_4",
    "mfrr_sum_mwh_roll_std_4",
    "hour",
    "day_of_week",
    "month",
    "is_weekend",
    "is_peak_hour",
    "hour_sin",
    "hour_cos",
    "dow_sin",
    "dow_cos",
    "month_sin",
    "month_cos"
]


trainer = RandomForestTrainer(
    df=df,
    target="imbalance_price",
    output_dir="rf_outputs",
    model_path="rf_model.joblib"
)

metrics = trainer.train(feature_columns=feature_columns)
print("Metrics:", metrics)


fi = trainer.plot_feature_importance(feature_columns=feature_columns, top_n=20)
print("Top features saved:", fi)
trainer.save_model()
