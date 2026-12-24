import pandas as pd
from pathlib import Path

# Find the project folder
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Load GDP dataset
DATA_DIR = PROJECT_DIR / "DATA" / "EXTERNAL"
file_path = DATA_DIR / "world_bank_gdp_per_capita.csv"

data = pd.read_csv(file_path)

print("GDP DATASET QUALITY CHECK")

# Dataset dimensions
print("\nDataset dimensions:")
print(data.shape)

# Year coverage
print("\nYear range:")
print(data["year"].min(), "to", data["year"].max())

# Duplicate country-year records
duplicates = data.duplicated(
    subset=["country_code", "year"]
).sum()

print("\nDuplicate country-year records:")
print(duplicates)

# Missing values
print("\nMissing values:")
print(data.isnull().sum())

# Unique country/economy codes
print("\nUnique country/economy codes:")
print(data["country_code"].nunique())

# Negative GDP values
negative_gdp = (data["gdp_per_capita"] < 0).sum()

print("\nNegative GDP values:")
print(negative_gdp)

print("\nGDP validation completed!")
# Investigate duplicate country-year records
duplicate_rows = data[
    data.duplicated(
        subset=["country_code", "year"],
        keep=False
    )
]

print("\nDUPLICATE RECORD DETAILS")
print(
    duplicate_rows.sort_values(
        by=["country_code", "year"]
    ).to_string(index=False)
)

# Investigate missing country codes
missing_codes = data[data["country_code"].isnull()]

print("\nRECORDS WITH MISSING COUNTRY CODES")
print(missing_codes.head(30).to_string(index=False))

# Validate the cleaned GDP dataset
clean_file = DATA_DIR / "world_bank_gdp_per_capita_clean.csv"
clean_data = pd.read_csv(clean_file)

print("\nCLEANED GDP DATASET VALIDATION")

print("\nDataset dimensions:")
print(clean_data.shape)

print("\nMissing country codes:")
print(clean_data["country_code"].isnull().sum())

print("\nDuplicate country-year records:")
print(
    clean_data.duplicated(
        subset=["country_code", "year"]
    ).sum()
)

print("\nMissing GDP values:")
print(clean_data["gdp_per_capita"].isnull().sum())

print("\nYear range:")
print(clean_data["year"].min(), "to", clean_data["year"].max())