
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.metrics import mean_absolute_error, mean_squared_error

# ============================================================
# 1. LOAD DATA
# ============================================================

split_df = pd.read_csv(
    "DATA/PROCESSED/ev_transition_time_split.csv"
)

linear_df = pd.read_csv(
    "DATA/PROCESSED/linear_ridge_predictions.csv"
)

rf_df = pd.read_csv(
    "DATA/PROCESSED/random_forest_predictions.csv"
)

# Only evaluate observations with a valid previous-year value
evaluation = split_df.dropna(
    subset=["ev_share_lag_1"]
).copy()

# ============================================================
# 2. CREATE STANDARDISED PREDICTION DATA
# ============================================================

all_predictions = []

# Persistence baseline
baseline = evaluation[
    evaluation["dataset_split"].isin(["validation", "test"])
][["country", "year", "ev_sales_share", "ev_share_lag_1",
   "dataset_split"]].copy()

baseline = baseline.rename(
    columns={"ev_share_lag_1": "prediction"}
)

baseline["model"] = "Persistence Baseline"
all_predictions.append(baseline)

# Linear and Ridge predictions
linear_df = linear_df.merge(
    evaluation[["country", "year", "dataset_split"]],
    on=["country", "year"],
    how="left"
)

linear_df = linear_df[
    linear_df["dataset_split"].isin(["validation", "test"])
].copy()

linear_df = linear_df.rename(
    columns={"prediction": "model_prediction"}
)

linear_df["prediction"] = linear_df["model_prediction"]

all_predictions.append(
    linear_df[
        ["country", "year", "ev_sales_share",
         "dataset_split", "model", "prediction"]
    ]
)

# Random Forest predictions
rf_df = rf_df.rename(
    columns={
        "random_forest_prediction": "prediction"
    }
)

all_predictions.append(
    rf_df[
        ["country", "year", "ev_sales_share",
         "dataset_split", "prediction"]
    ].assign(model="Random Forest")
)

combined = pd.concat(
    all_predictions,
    ignore_index=True
)

combined["error"] = (
    combined["prediction"] - combined["ev_sales_share"]
)

combined["absolute_error"] = combined["error"].abs()

# ============================================================
# 3. MODEL PERFORMANCE COMPARISON
# ============================================================

metrics = []

for (model_name, split_name), group in combined.groupby(
    ["model", "dataset_split"]
):

    actual = group["ev_sales_share"]
    predicted = group["prediction"]

    metrics.append({
        "model": model_name,
        "dataset": split_name,
        "observations": len(group),
        "MAE": mean_absolute_error(actual, predicted),
        "RMSE": np.sqrt(mean_squared_error(actual, predicted)),
        "Mean_Error": group["error"].mean()
    })

metrics_df = pd.DataFrame(metrics)

print("\nMODEL PERFORMANCE COMPARISON")
print(metrics_df.round(4).to_string(index=False))

# ============================================================
# 4. COUNTRY-LEVEL TEST ERROR ANALYSIS
# ============================================================

test_data = combined[
    combined["dataset_split"] == "test"
].copy()

country_errors = (
    test_data.groupby(["model", "country"])
    .agg(
        observations=("error", "count"),
        MAE=("absolute_error", "mean"),
        Mean_Error=("error", "mean")
    )
    .reset_index()
)

print("\nCOUNTRIES WITH HIGHEST TEST MAE")
for model_name in country_errors["model"].unique():

    print(f"\n{model_name}")

    print(
        country_errors[
            country_errors["model"] == model_name
        ].nlargest(5, "MAE").round(4).to_string(index=False)
    )

# ============================================================
# 5. YEAR-LEVEL TEST ERROR ANALYSIS
# ============================================================

year_errors = (
    test_data.groupby(["model", "year"])
    .agg(
        observations=("error", "count"),
        MAE=("absolute_error", "mean"),
        RMSE=("error", lambda x: np.sqrt(np.mean(x ** 2))),
        Mean_Error=("error", "mean")
    )
    .reset_index()
)

print("\nTEST ERROR BY YEAR")
print(year_errors.round(4).to_string(index=False))

# ============================================================
# 6. SAVE REPORTS
# ============================================================

Path("reports").mkdir(exist_ok=True)

metrics_df.to_csv(
    "reports/model_comparison_summary.csv",
    index=False
)

country_errors.to_csv(
    "reports/test_country_errors.csv",
    index=False
)

year_errors.to_csv(
    "reports/test_year_errors.csv",
    index=False
)

combined.to_csv(
    "DATA/PROCESSED/all_model_predictions.csv",
    index=False
)

print("\nALL ANALYSIS FILES SAVED SUCCESSFULLY")
