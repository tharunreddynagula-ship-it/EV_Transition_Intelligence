
import pandas as pd
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error

# Load chronological dataset
df = pd.read_csv(
    "DATA/PROCESSED/ev_transition_time_split.csv"
)

# Evaluate validation and test separately
results = []
predictions = []

for split in ["validation", "test"]:

    subset = df[
        (df["dataset_split"] == split)
        & (df["ev_share_lag_1"].notna())
    ].copy()

    y_true = subset["ev_sales_share"]
    y_pred = subset["ev_share_lag_1"]

    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))

    results.append({
        "dataset": split,
        "observations": len(subset),
        "MAE": mae,
        "RMSE": rmse
    })

    subset["baseline_prediction"] = y_pred
    predictions.append(subset)

    print(f"\n{split.upper()} BASELINE")
    print("Observations:", len(subset))
    print("MAE:", round(mae, 4))
    print("RMSE:", round(rmse, 4))

# Combine and save results
results_df = pd.DataFrame(results)

results_df.to_csv(
    "reports/final_baseline_metrics.csv",
    index=False
)

prediction_df = pd.concat(predictions, ignore_index=True)

prediction_df.to_csv(
    "DATA/PROCESSED/final_baseline_predictions.csv",
    index=False
)

print("\nFINAL BASELINE SUMMARY")
print(results_df.to_string(index=False))

print("\nBaseline evaluation completed.")
