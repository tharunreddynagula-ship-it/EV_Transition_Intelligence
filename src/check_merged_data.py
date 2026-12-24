
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DIR = PROJECT_DIR / "DATA" / "PROCESSED"

# Load merged dataset
data = pd.read_csv(
    PROCESSED_DIR / "ev_sales_gdp_merged.csv"
)

# Find rows with missing GDP values
missing_gdp = data[data["gdp_per_capita"].isna()]

print("ROWS WITH MISSING GDP PER CAPITA")

print(missing_gdp)

print("\nNumber of missing GDP values:")
print(len(missing_gdp))
