
import pandas as pd
from pathlib import Path

# Project paths
ROOT = Path(__file__).resolve().parent.parent
INPUT_FILE = ROOT / "DATA" / "RAW" / "iea_global_ev_data.xlsx"
OUTPUT_FILE = ROOT / "DATA" / "PROCESSED" / "energy_indicators.csv"

# Indicators to extract
PARAMETERS = [
    "EV charging points",
    "Oil displacement Mlge",
    "Electricity demand",
    "Battery deployment",
]

# Load the IEA historical data
print("Loading IEA dataset...")
df = pd.read_excel(
    INPUT_FILE,
    sheet_name="GEVO_EV_2026"
)

# Keep historical observations only
energy = df[
    (df["category"] == "Historical")
    & (df["parameter"].isin(PARAMETERS))
].copy()

# Retain original information and useful identifiers
columns = [
    "region_country",
    "parameter",
    "mode",
    "powertrain",
    "year",
    "unit",
    "value",
]

energy = energy[columns].copy()

# Rename columns for consistency
energy = energy.rename(
    columns={
        "region_country": "region",
        "parameter": "indicator",
    }
)

# Sort records
energy = energy.sort_values(
    ["indicator", "region", "year", "mode", "powertrain"]
).reset_index(drop=True)

# Validate records
duplicate_columns = [
    "region",
    "indicator",
    "year",
    "mode",
    "powertrain",
]

duplicate_count = energy.duplicated(
    subset=duplicate_columns
).sum()

if duplicate_count > 0:
    raise ValueError(
        f"Found {duplicate_count} duplicate records."
    )

# Save processed dataset
OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

energy.to_csv(
    OUTPUT_FILE,
    index=False
)

# Display summary
print("\nExtraction completed successfully.")
print(f"Output file: {OUTPUT_FILE}")
print(f"Dataset shape: {energy.shape}")
print(f"Unique regions: {energy['region'].nunique()}")
print(f"Indicators: {energy['indicator'].nunique()}")
print(f"Year range: {energy['year'].min()}–{energy['year'].max()}")
print(f"Missing values: {energy.isna().sum().sum()}")
print(f"Duplicate records: {duplicate_count}")

print("\nRecords by indicator:")
print(energy.groupby("indicator").size().to_string())

print("\nFirst five records:")
print(energy.head().to_string(index=False))
