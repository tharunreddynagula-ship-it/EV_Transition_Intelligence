
import pandas as pd
from pathlib import Path

# Find the main project folder
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Find the processed data folder
DATA_DIR = PROJECT_DIR / "DATA" / "PROCESSED"

# Load our country EV sales dataset
file_path = DATA_DIR / "ev_sales_by_country.csv"

data = pd.read_csv(file_path)

print("EV SALES DATA VALIDATION")

# 1. Check dataset size
print("\nDataset size:")
print(data.shape)

# 2. Check column names
print("\nColumn names:")
print(data.columns.tolist())

# 3. Check missing values
print("\nMissing values:")
print(data.isnull().sum())

# 4. Check duplicate rows
print("\nDuplicate rows:")
print(data.duplicated().sum())

# 5. Display all country and region names
print("\nCountry and region names:")
print(data["region_country"].to_list())

print("\nValidation completed!")

# Task 2: Investigate missing values

print("\nMISSING VALUE ANALYSIS")

# Count missing values in each year
missing_counts = data.isnull().sum()

# Calculate missing percentage
missing_percentage = (missing_counts / len(data)) * 100

# Create a summary table
missing_summary = pd.DataFrame({
    "Missing Values": missing_counts,
    "Missing Percentage": missing_percentage.round(2)
})

print("\nMissing value summary:")
print(missing_summary)

# Task 3: Identify countries with missing EV sales data

print("\nCOUNTRIES WITH MISSING VALUES")

# Select only the year columns
year_columns = [
    column for column in data.columns
    if column != "region_country"
]

# Check each year
for year in year_columns:

    # Find countries with missing values
    missing_countries = data.loc[
        data[year].isnull(),
        "region_country"
    ].tolist()

    print(f"\nYear: {year}")
    print("Number of missing values:", len(missing_countries))
    print("Countries:", missing_countries)
