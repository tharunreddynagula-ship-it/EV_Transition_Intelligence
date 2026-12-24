
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


# --------------------------------------------------
# 1. PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "DATA" / "PROCESSED"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD EXISTING RESULTS
# --------------------------------------------------

predictions_path = DATA_DIR / "all_model_predictions.csv"
comparison_path = REPORT_DIR / "model_comparison_summary.csv"
country_errors_path = REPORT_DIR / "test_country_errors.csv"
year_errors_path = REPORT_DIR / "test_year_errors.csv"

predictions = pd.read_csv(predictions_path)
comparison = pd.read_csv(comparison_path)
country_errors = pd.read_csv(country_errors_path)
year_errors = pd.read_csv(year_errors_path)

required_columns = {
    "country",
    "year",
    "ev_sales_share",
    "prediction",
    "dataset_split",
    "model",
}

missing_columns = required_columns - set(predictions.columns)

if missing_columns:
    raise ValueError(f"Missing prediction columns: {missing_columns}")

print("All existing result files loaded successfully.")


# --------------------------------------------------
# 3. FILTER TEST RESULTS
# --------------------------------------------------

test = predictions[
    predictions["dataset_split"].str.lower() == "test"
].copy()

if test.empty:
    raise ValueError("No test predictions found.")

test["error"] = test["prediction"] - test["ev_sales_share"]
test["absolute_error"] = test["error"].abs()

models = sorted(test["model"].dropna().unique())

print("\nTest observations:", len(test))
print("Models:", models)


# --------------------------------------------------
# 4. FINAL TEST METRICS
# --------------------------------------------------

test_metrics = (
    test.groupby("model")
    .agg(
        observations=("error", "count"),
        MAE=("absolute_error", "mean"),
        RMSE=("error", lambda x: (x.pow(2).mean()) ** 0.5),
        Mean_Error=("error", "mean"),
    )
    .reset_index()
    .sort_values("MAE")
)

test_metrics.to_csv(
    REPORT_DIR / "sprint3_final_test_metrics.csv",
    index=False
)

print("\nFINAL TEST METRICS")
print(test_metrics.round(4).to_string(index=False))


# --------------------------------------------------
# 5. CHART: ACTUAL VS PREDICTED
# --------------------------------------------------

for model in models:

    model_data = test[test["model"] == model]

    plt.figure(figsize=(8, 6))

    plt.scatter(
        model_data["ev_sales_share"],
        model_data["prediction"],
        alpha=0.65
    )

    minimum = min(
        model_data["ev_sales_share"].min(),
        model_data["prediction"].min()
    )

    maximum = max(
        model_data["ev_sales_share"].max(),
        model_data["prediction"].max()
    )

    plt.plot(
        [minimum, maximum],
        [minimum, maximum],
        linestyle="--"
    )

    plt.xlabel("Actual EV Sales Share (%)")
    plt.ylabel("Predicted EV Sales Share (%)")
    plt.title(f"Actual vs Predicted: {model}")
    plt.tight_layout()

    filename = (
        "actual_vs_predicted_"
        + model.lower().replace(" ", "_")
        + ".png"
    )

    plt.savefig(REPORT_DIR / filename, dpi=300)
    plt.close()

print("\nActual vs predicted charts saved.")


# --------------------------------------------------
# 6. CHART: TEST MAE BY MODEL
# --------------------------------------------------

plt.figure(figsize=(9, 6))

plt.bar(
    test_metrics["model"],
    test_metrics["MAE"]
)

plt.xlabel("Model")
plt.ylabel("Mean Absolute Error (percentage points)")
plt.title("Test MAE Comparison")
plt.xticks(rotation=20, ha="right")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "sprint3_test_mae_comparison.png",
    dpi=300
)

plt.close()


# --------------------------------------------------
# 7. CHART: YEAR-LEVEL TEST MAE
# --------------------------------------------------

test_years = year_errors.copy()

test_years = test_years.sort_values(["year", "model"])

plt.figure(figsize=(10, 6))

for model in sorted(test_years["model"].unique()):

    model_data = test_years[
        test_years["model"] == model
    ]

    plt.plot(
        model_data["year"],
        model_data["MAE"],
        marker="o",
        label=model
    )

plt.xlabel("Year")
plt.ylabel("MAE (percentage points)")
plt.title("Test Prediction Error by Year")
plt.xticks(sorted(test_years["year"].unique()))
plt.legend()
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "sprint3_yearly_test_errors.png",
    dpi=300
)

plt.close()


# --------------------------------------------------
# 8. CHART: TOP 10 COUNTRY ERRORS PER MODEL
# --------------------------------------------------

for model in sorted(country_errors["model"].unique()):

    model_data = country_errors[
        country_errors["model"] == model
    ].nlargest(10, "MAE")

    plt.figure(figsize=(10, 6))

    plt.barh(
        model_data["country"],
        model_data["MAE"]
    )

    plt.xlabel("MAE (percentage points)")
    plt.ylabel("Country")
    plt.title(f"10 Highest Country Errors: {model}")
    plt.gca().invert_yaxis()
    plt.tight_layout()

    filename = (
        "country_errors_"
        + model.lower().replace(" ", "_")
        + ".png"
    )

    plt.savefig(REPORT_DIR / filename, dpi=300)
    plt.close()

print("Country error charts saved.")


# --------------------------------------------------
# 9. REPRODUCIBILITY AND RESULTS DOCUMENTATION
# --------------------------------------------------

best_model = test_metrics.iloc[0]

documentation = f"""
SPRINT 3 - MODELLING AND EVALUATION
EV Transition Intelligence

1. TARGET
EV sales share for new passenger cars, measured in percent.

2. DATA
Historical IEA data covering 2010-2025.
The modelling dataset contains country-year observations.

3. FEATURES
- Previous year's EV sales share
- GDP per capita (log transformed)
- Population (log transformed)
- Year
- Country

4. DATA SPLIT
Training: 2010-2020
Validation: 2021-2022
Testing: 2023-2025

5. MODELS
- Persistence Baseline
- Linear Regression
- Ridge Regression
- Random Forest

6. EVALUATION
Mean Absolute Error (MAE)
Root Mean Squared Error (RMSE)

Errors are measured in EV sales-share percentage points.

7. BEST TEST RESULT
Model: {best_model['model']}
Observations: {int(best_model['observations'])}
MAE: {best_model['MAE']:.4f}
RMSE: {best_model['RMSE']:.4f}

8. INTERPRETATION
The lowest test MAE identifies the best-performing model
among the evaluated approaches on the held-out test data.

9. LIMITATIONS
- Historical coverage differs between countries.
- Charging infrastructure coverage is incomplete.
- One country has a missing GDP observation.
- Country categories unseen during training may not have
  learned country-specific effects.
- Country-level error summaries use only a small number
  of test-year observations.
- The evaluation uses actual previous-year EV share for
  one-year-ahead predictions. It is not a recursive
  multi-year forecasting experiment.
- Predictive associations do not establish causation.

10. REPRODUCIBILITY
Existing processed datasets, prediction files, model
comparison results and evaluation scripts are retained
in the project DATA and reports directories.
"""

with open(
    REPORT_DIR / "sprint3_results_and_reproducibility.txt",
    "w",
    encoding="utf-8"
) as file:
    file.write(documentation)


# --------------------------------------------------
# 10. COMPLETION SUMMARY
# --------------------------------------------------

print("\nSPRINT 3 RESULTS FINALISATION COMPLETED")

print("\nNew files saved in reports:")

for file in sorted(REPORT_DIR.glob("sprint3_*")):
    print("-", file.name)

for file in sorted(REPORT_DIR.glob("actual_vs_predicted_*.png")):
    print("-", file.name)

for file in sorted(REPORT_DIR.glob("country_errors_*.png")):
    print("-", file.name)
