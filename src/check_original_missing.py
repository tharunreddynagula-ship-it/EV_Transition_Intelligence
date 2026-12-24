import pandas as pd
from pathlib import Path

# Find the project folder
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Original IEA Excel file
RAW_DIR = PROJECT_DIR / "DATA" / "RAW"
excel_path = RAW_DIR / "iea_global_ev_data.xlsx"

# Load the original EV sales sheet
original_data = pd.read_excel(
    excel_path,
    sheet_name="EV sales countries",
    header=7
)

# Remove completely empty columns
original_data = original_data.dropna(axis=1, how="all")

# Remove completely empty rows
original_data = original_data.dropna(how="all")

# Load our processed dataset
PROCESSED_DIR = PROJECT_DIR / "DATA" / "PROCESSED"
processed_path = PROCESSED_DIR / "ev_sales_by_country.csv"

processed_data = pd.read_csv(processed_path)

# Count missing values in both datasets
original_missing = original_data.isnull().sum().sum()
processed_missing = processed_data.isnull().sum().sum()

print("ORIGINAL VS PROCESSED DATA CHECK")

print("\nOriginal Excel dataset:")
print("Dimensions:", original_data.shape)
print("Missing values:", original_missing)

print("\nProcessed CSV dataset:")
print("Dimensions:", processed_data.shape)
print("Missing values:", processed_missing)

print("\nComparison completed!")