
import pandas as pd
from pathlib import Path

# Locate the project
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Locate the raw data folder
RAW_DATA_DIR = PROJECT_DIR / "DATA" / "RAW"

# Find all CSV files
csv_files = list(RAW_DATA_DIR.glob("*.csv"))

print("CSV files found:", len(csv_files))

for file in csv_files:
    print("\n------------------------------")
    print("FILE:", file.name)

    data = pd.read_csv(file)

    print("\nFirst 5 rows:")
    print(data.head())

    print("\nNumber of rows and columns:")
    print(data.shape)

    print("\nColumn names:")
    print(data.columns.tolist())

    print("\nMissing values:")
    print(data.isnull().sum())
