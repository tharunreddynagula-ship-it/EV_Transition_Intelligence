
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DIR = PROJECT_DIR / "DATA" / "PROCESSED"

# Load merged dataset
data = pd.read_csv(
    PROCESSED_DIR / "ev_sales_gdp_merged.csv"
)

print("MERGED DATASET VALIDATION")

# 1. Dataset dimensions
print("\nDataset shape:")
print(data.shape)

# 2. Missing values
print("\nMissing values:")
print(data.isnull().sum())

# 3. Duplicate country-year records
duplicates = data.duplicated(
    subset=["country", "year"]
).sum()

print("\nDuplicate country-year records:")
print(duplicates)

# 4. Country count
print("\nUnique countries:")
print(data["country"].nunique())

# 5. Year range
print("\nYear range:")
print(data["year"].min(), "to", data["year"].max())

# 6. Negative values
print("\nNegative EV sales:")
print((data["ev_sales"] < 0).sum())

print("\nNegative GDP values:")
print((data["gdp_per_capita"] < 0).sum())

print("\nVALIDATION COMPLETED")
