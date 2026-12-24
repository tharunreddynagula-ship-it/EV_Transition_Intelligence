
import pandas as pd
import numpy as np

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

# ============================================================
# 1. LOAD DATA
# ============================================================

df = pd.read_csv(
    "DATA/PROCESSED/ev_transition_time_split.csv"
)

df = df.dropna(subset=["ev_share_lag_1"]).copy()

numeric_features = [
    "ev_share_lag_1",
    "log_gdp_per_capita",
    "log_population",
    "year"
]

categorical_features = ["country"]
features = numeric_features + categorical_features
target = "ev_sales_share"

train = df[df["dataset_split"] == "train"].copy()
validation = df[df["dataset_split"] == "validation"].copy()
test = df[df["dataset_split"] == "test"].copy()

X_train = train[features]
y_train = train[target]

print("TRAINING OBSERVATIONS:", len(train))
print("VALIDATION OBSERVATIONS:", len(validation))
print("TEST OBSERVATIONS:", len(test))

# ============================================================
# 2. PREPROCESSING
# ============================================================

numeric_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median"))
])

categorical_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer(transformers=[
    ("numeric", numeric_transformer, numeric_features),
    ("categorical", categorical_transformer, categorical_features)
])

# ============================================================
# 3. RANDOM FOREST MODEL
# ============================================================

model = Pipeline(steps=[
    ("preprocessor", preprocessor),
    ("regressor", RandomForestRegressor(
        n_estimators=300,
        max_depth=8,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    ))
])

# ============================================================
# 4. TRAIN MODEL
# ============================================================

model.fit(X_train, y_train)

print("\nRandom Forest training completed.")

# ============================================================
# 5. EVALUATE MODEL AND BASELINE
# ============================================================

results = []
predictions = []

for split_name, split_data in [
    ("validation", validation),
    ("test", test)
]:

    X = split_data[features]
    y_true = split_data[target]

    # Random Forest predictions
    y_pred = model.predict(X)

    rf_mae = mean_absolute_error(y_true, y_pred)
    rf_rmse = np.sqrt(mean_squared_error(y_true, y_pred))

    print(f"\n{split_name.upper()} - RANDOM FOREST")
    print("Observations:", len(split_data))
    print("MAE:", round(rf_mae, 4))
    print("RMSE:", round(rf_rmse, 4))

    results.append({
        "model": "Random Forest",
        "dataset": split_name,
        "observations": len(split_data),
        "MAE": rf_mae,
        "RMSE": rf_rmse
    })

    # Persistence baseline on identical observations
    baseline_pred = split_data["ev_share_lag_1"]

    baseline_mae = mean_absolute_error(
        y_true, baseline_pred
    )

    baseline_rmse = np.sqrt(
        mean_squared_error(y_true, baseline_pred)
    )

    results.append({
        "model": "Persistence Baseline",
        "dataset": split_name,
        "observations": len(split_data),
        "MAE": baseline_mae,
        "RMSE": baseline_rmse
    })

    # Save predictions
    prediction_result = split_data[
        ["country", "year", target, "ev_share_lag_1"]
    ].copy()

    prediction_result["random_forest_prediction"] = y_pred
    prediction_result["dataset_split"] = split_name

    predictions.append(prediction_result)

# ============================================================
# 6. SAVE RESULTS
# ============================================================

results_df = pd.DataFrame(results)

results_df.to_csv(
    "reports/random_forest_metrics.csv",
    index=False
)

predictions_df = pd.concat(
    predictions,
    ignore_index=True
)

predictions_df.to_csv(
    "DATA/PROCESSED/random_forest_predictions.csv",
    index=False
)

print("\nFINAL RANDOM FOREST COMPARISON")
print(results_df.to_string(index=False))

print("\nRESULTS SAVED SUCCESSFULLY")
