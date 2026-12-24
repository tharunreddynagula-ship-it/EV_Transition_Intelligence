import pandas as pd
from pathlib import Path

# Find the project folder
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Load processed EV sales data
DATA_DIR = PROJECT_DIR / "DATA" / "PROCESSED"
file_path = DATA_DIR / "ev_sales_by_country.csv"

data = pd.read_csv(file_path)

# Display all country/region names
print("ALL COUNTRY/REGION NAMES")
print("=" * 40)

for number, name in enumerate(data["region_country"], start=1):
    print(f"{number}. {name}")

print("\nTotal unique names:", data["region_country"].nunique())

print("\nInspection completed!")