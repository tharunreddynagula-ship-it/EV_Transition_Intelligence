
import pandas as pd
from pathlib import Path

# Find project folder
PROJECT_DIR = Path(__file__).resolve().parent.parent

# File location
PROCESSED_DIR = PROJECT_DIR / "DATA" / "PROCESSED"

# Load merged dataset
data = pd.read_csv(
    PROCESSED_DIR / "ev_sales_gdp_merged.csv"
)

# Calculate descriptive statistics
print("EV SALES AND GDP PER CAPITA - DESCRIPTIVE STATISTICS")

print("\nEV SALES STATISTICS")
print(data["ev_sales"].describe())

print("\nGDP PER CAPITA STATISTICS")
print(data["gdp_per_capita"].describe())

# Calculate correlation using available pairs
correlation_data = data.dropna(
    subset=["ev_sales", "gdp_per_capita"]
)

correlation = correlation_data["ev_sales"].corr(
    correlation_data["gdp_per_capita"]
)

print("\nEV SALES AND GDP CORRELATION")
print("Pearson correlation:", round(correlation, 3))
print("Observations used:", len(correlation_data))
