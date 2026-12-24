import pandas as pd
from pathlib import Path

# Find the project folder
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Load the long-format dataset
DATA_DIR = PROJECT_DIR / "DATA" / "PROCESSED"
file_path = DATA_DIR / "ev_sales_long.csv"

data = pd.read_csv(file_path)

# Count missing EV sales values for each year
missing_by_year = (
    data.groupby("year")["ev_sales"]
    .apply(lambda values: values.isnull().sum())
    .reset_index(name="missing_values")
)

# Calculate the percentage of missing values
total_countries = data["country"].nunique()

missing_by_year["missing_percentage"] = (
    missing_by_year["missing_values"] / total_countries * 100
)

print("MISSING EV SALES VALUES BY YEAR")
print(missing_by_year.to_string(index=False))

# Save the results
output_path = DATA_DIR / "missing_values_by_year.csv"
missing_by_year.to_csv(output_path, index=False)

print("\nReport saved successfully!")
print("Location:", output_path)