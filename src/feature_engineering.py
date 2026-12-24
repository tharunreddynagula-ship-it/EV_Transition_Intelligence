
import pandas as pd
import numpy as np
from pathlib import Path

# 1. Load final modelling dataset
df = pd.read_csv(
    "DATA/PROCESSED/final_modelling_dataset.csv"
)

df = df.sort_values(
    ["country", "year"]
).reset_index(drop=True)

print("ORIGINAL DATASET:", df.shape)

# 2. Create previous-year EV sales share
df["previous_year"] = (
    df.groupby("country")["year"].shift(1)
)

df["ev_share_lag_1"] = (
    df.groupby("country")["ev_sales_share"].shift(1)
)

# Keep lag 1 only when the previous observation is
# exactly one calendar year earlier
df.loc[
    df["year"] - df["previous_year"] != 1,
    "ev_share_lag_1"
] = np.nan

# 3. Create two-years-previous EV sales share
df["previous_year_2"] = (
    df.groupby("country")["year"].shift(2)
)

df["ev_share_lag_2"] = (
    df.groupby("country")["ev_sales_share"].shift(2)
)

# Keep lag 2 only when the observation is exactly
# two calendar years earlier
df.loc[
    df["year"] - df["previous_year_2"] != 2,
    "ev_share_lag_2"
] = np.nan

# 4. Create logarithmic economic features
df["log_gdp_per_capita"] = np.log1p(
    df["gdp_per_capita"]
)

df["log_population"] = np.log1p(
    df["population"]
)

# 5. Remove temporary columns
df = df.drop(
    columns=["previous_year", "previous_year_2"]
)

# 6. Validate features
print("\nFEATURE DATASET SHAPE:", df.shape)

print("\nFEATURE COLUMNS:")
print(df.columns.tolist())

print("\nMISSING VALUES:")
print(df.isna().sum())

print("\nDUPLICATE COUNTRY-YEAR RECORDS:")
print(df.duplicated(["country", "year"]).sum())

print("\nLAG 1 AVAILABLE:", df["ev_share_lag_1"].notna().sum())
print("LAG 2 AVAILABLE:", df["ev_share_lag_2"].notna().sum())

# 7. Save engineered dataset
output = Path(
    "DATA/PROCESSED/ev_transition_features.csv"
)

df.to_csv(output, index=False)

print("\nFEATURE ENGINEERING COMPLETED")
print("Saved to:", output)
