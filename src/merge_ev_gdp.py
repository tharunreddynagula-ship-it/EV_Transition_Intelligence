
import pandas as pd
from pathlib import Path

# Find the project folder
PROJECT_DIR = Path(__file__).resolve().parent.parent

# File locations
PROCESSED_DIR = PROJECT_DIR / "DATA" / "PROCESSED"
EXTERNAL_DIR = PROJECT_DIR / "DATA" / "EXTERNAL"

# Load EV sales data
ev_data = pd.read_csv(
    PROCESSED_DIR / "ev_sales_long.csv"
)

# Load cleaned GDP data
gdp_data = pd.read_csv(
    EXTERNAL_DIR / "world_bank_gdp_per_capita_clean.csv"
)

# Country name mapping
country_mapping = {
    "Czech Republic": "Czechia",
    "Korea": "Korea, Rep.",
    "Russia": "Russian Federation",
    "Slovakia": "Slovak Republic",
    "USA": "United States"
}

# Standardise IEA country names
ev_data["country"] = ev_data["country"].replace(country_mapping)

# Keep only the required GDP columns
gdp_data = gdp_data[
    ["country", "year", "gdp_per_capita"]
]

# Merge EV sales and GDP using country and year
merged_data = pd.merge(
    ev_data,
    gdp_data,
    on=["country", "year"],
    how="left"
)

# Save the merged dataset
output_file = PROCESSED_DIR / "ev_sales_gdp_merged.csv"
merged_data.to_csv(output_file, index=False)

# Display results
print("DATA MERGING COMPLETED")

print("\nMerged dataset shape:", merged_data.shape)

print("\nFirst 10 rows:")
print(merged_data.head(10))

print("\nMissing values:")
print(merged_data.isnull().sum())

print("\nCountries:", merged_data["country"].nunique())
print("Years:", merged_data["year"].min(), "to", merged_data["year"].max())

print("\nSaved file:", output_file)
