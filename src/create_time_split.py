
import pandas as pd

# Load the original feature dataset
df = pd.read_csv(
    "DATA/PROCESSED/ev_transition_features.csv"
)

# Assign chronological dataset splits
df["dataset_split"] = "train"

df.loc[
    df["year"].between(2021, 2022),
    "dataset_split"
] = "validation"

df.loc[
    df["year"].between(2023, 2025),
    "dataset_split"
] = "test"

# Save recovered dataset
output = "DATA/PROCESSED/ev_transition_time_split.csv"

df.to_csv(output, index=False)

# Validate recovery
print("\nTIME-BASED SPLIT RECOVERED")
print("Dataset shape:", df.shape)
print("\nSplit distribution:")

print(
    df.groupby("dataset_split")
    .agg(
        observations=("year", "count"),
        countries=("country", "nunique"),
        first_year=("year", "min"),
        last_year=("year", "max")
    )
)

print("\nMissing lag-1 values:")
print(df.groupby("dataset_split")["ev_share_lag_1"].apply(
    lambda x: x.isna().sum()
))

print("\nSaved to:", output)
