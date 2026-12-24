
import pandas as pd
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error

# Load the EV sales share dataset
df = pd.read_csv("DATA/PROCESSED/ev_sales_share.csv")

# Sort by country and year
df = df.sort_values(["country", "year"]).copy()

# Get the previous year's share for each country
df["previous_year"] = df.groupby("country")["year"].shift(1)
df["previous_share"] = df.groupby("country")["ev_sales_share"].shift(1)

# Keep only consecutive year pairs
baseline = df[df["year"] - df["previous_year"] == 1].copy()

# Actual and predicted values
y_true = baseline["ev_sales_share"]
y_pred = baseline["previous_share"]

# Calculate evaluation metrics
mae = mean_absolute_error(y_true, y_pred)
rmse = np.sqrt(mean_squared_error(y_true, y_pred))

# Display results
print("PERSISTENCE BASELINE RESULTS")
print("----------------------------")
print("Evaluation observations:", len(baseline))
print("Countries:", baseline["country"].nunique())
print("MAE:", round(mae, 4))
print("RMSE:", round(rmse, 4))

# Save baseline predictions
baseline[["country", "year", "ev_sales_share", "previous_share"]].rename(
    columns={
        "ev_sales_share": "actual_share",
        "previous_share": "predicted_share"
    }
).to_csv("DATA/PROCESSED/baseline_predictions.csv", index=False)

print("\nPredictions saved to DATA/PROCESSED/baseline_predictions.csv")
