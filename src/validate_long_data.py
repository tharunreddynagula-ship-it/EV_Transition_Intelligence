
import pandas as pd
from pathlib import Path

# Find project folders
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "DATA" / "PROCESSED"

# Load transformed dataset
file_path = DATA_DIR / "ev_sales_long.csv"
data = pd.read_csv(file_path)

print("LONG DATASET QUALITY CHECK")

# 1. Dataset dimensions
print("\nDataset dimensions:")
print(data.shape)

# 2. Check years
print("\nYear range:")
print(data["year"].min(), "to", data["year"].max())

# 3. Check duplicate country-year combinations
duplicates = data.duplicated(
    subset=["country", "year"]
).sum()

print("\nDuplicate country-year records:")
print(duplicates)

# 4. Check negative sales
negative_values = (data["ev_sales"] < 0).sum()

print("\nNegative EV sales values:")
print(negative_values)

# 5. Check missing values
print("\nMissing values:")
print(data.isnull().sum())

# 6. Check unique countries/regions
print("\nUnique countries/regions:")
print(data["country"].nunique())

print("\nQuality check completed!")
