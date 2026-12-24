import pandas as pd
from pathlib import Path

# Find the project folder
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Load the original GDP dataset
DATA_DIR = PROJECT_DIR / "DATA" / "EXTERNAL"
input_path = DATA_DIR / "world_bank_gdp_per_capita.csv"

data = pd.read_csv(input_path)

print("ORIGINAL GDP DATA:", data.shape)

# Keep only entries with valid country codes
clean_data = data[
    data["country_code"].notna()
].copy()

# Sort the data by country and year
clean_data = clean_data.sort_values(
    by=["country", "year"]
)

# Save the cleaned dataset
output_path = DATA_DIR / "world_bank_gdp_per_capita_clean.csv"

clean_data.to_csv(output_path, index=False)

# Display results
print("\nGDP CLEANING COMPLETED!")

print("\nCleaned dataset dimensions:")
print(clean_data.shape)

print("\nRemaining missing GDP values:")
print(clean_data["gdp_per_capita"].isnull().sum())

print("\nUnique country codes:")
print(clean_data["country_code"].nunique())

print("\nFile saved at:")
print(output_path)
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