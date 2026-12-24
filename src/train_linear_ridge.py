
import pandas as pd
import numpy as np

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error

# ============================================================
# 1. LOAD DATA
# ============================================================

df = pd.read_csv(
    "DATA/PROCESSED/ev_transition_time_split.csv"
)

# Use lag 1 because this is a one-year-ahead prediction task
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

# ============================================================
# 2. PREPARE TRAINING, VALIDATION AND TEST DATA
# ============================================================

train = df[df["dataset_split"] == "train"].copy()
validation = df[df["dataset_split"] == "validation"].copy()
test = df[df["dataset_split"] == "test"].copy()

X_train = train[features]
y_train = train[target]

print("TRAINING OBSERVATIONS:", len(train))
print("VALIDATION OBSERVATIONS:", len(validation))
print("TEST OBSERVATIONS:", len(test))

# ============================================================
# 3. CREATE PREPROCESSING PIPELINE
# ============================================================

numeric_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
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
# 4. DEFINE MODELS
# ============================================================

models = {
    "Linear Regression": LinearRegression(),
    "Ridge Regression": Ridge(alpha=1.0)
}

results = []
predictions = []

# ============================================================
# 5. TRAIN AND EVALUATE MODELS
# ============================================================

for model_name, estimator in models.items():

    pipeline = Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("model", estimator)
    ])

    # Train using training data only
    pipeline.fit(X_train, y_train)

    print(f"\n{model_name}")

    for split_name, split_data in [
        ("validation", validation),
        ("test", test)
    ]:

        X = split_data[features]
        y_true = split_data[target]

        y_pred = pipeline.predict(X)

        mae = mean_absolute_error(y_true, y_pred)
        rmse = np.sqrt(mean_squared_error(y_true, y_pred))

        print(f"\n{split_name.upper()}")
        print("Observations:", len(split_data))
        print("MAE:", round(mae, 4))
        print("RMSE:", round(rmse, 4))

        results.append({
            "model": model_name,
            "dataset": split_name,
            "observations": len(split_data),
            "MAE": mae,
            "RMSE": rmse
        })

        prediction_result = split_data[
            ["country", "year", target]
        ].copy()

        prediction_result["model"] = model_name
        prediction_result["prediction"] = y_pred

        predictions.append(prediction_result)

# ============================================================
# 6. SAVE RESULTS
# ============================================================

results_df = pd.DataFrame(results)

results_df.to_csv(
    "reports/linear_ridge_metrics.csv",
    index=False
)

predictions_df = pd.concat(
    predictions,
    ignore_index=True
)

predictions_df.to_csv(
    "DATA/PROCESSED/linear_ridge_predictions.csv",
    index=False
)

print("\nMODEL COMPARISON")
print(results_df.to_string(index=False))

print("\nRESULTS SAVED SUCCESSFULLY")
