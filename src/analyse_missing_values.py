import pandas as pd
from pathlib import Path

# Find the project folder
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Locate the long-format dataset
DATA_DIR = PROJECT_DIR / "DATA" / "PROCESSED"
file_path = DATA_DIR / "ev_sales_long.csv"

# Load the dataset
data = pd.read_csv(file_path)

# Count missing values for each country/region
missing_by_country = (
    data.groupby("country")["ev_sales"]
    .apply(lambda values: values.isnull().sum())
    .reset_index(name="missing_years")
)

# Keep only countries/regions with missing values
missing_by_country = missing_by_country[
    missing_by_country["missing_years"] > 0
]

# Sort from most missing values to least
missing_by_country = missing_by_country.sort_values(
    by="missing_years",
    ascending=False
)

print("MISSING VALUES BY COUNTRY/REGION")
print(missing_by_country.to_string(index=False))

print("\nTotal missing values:", data["ev_sales"].isnull().sum())
output_path = DATA_DIR / "missing_values_by_country.csv"
missing_by_country.to_csv(output_path, index=False)

print("\nReport saved to:", output_path)