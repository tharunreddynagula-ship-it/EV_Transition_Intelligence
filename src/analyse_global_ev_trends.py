
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_DIR / "DATA" / "PROCESSED"

# Load country-level EV sales data
data = pd.read_csv(
    PROCESSED_DIR / "ev_sales_by_country.csv"
)

# Calculate total EV sales for each year
year_columns = [
    column for column in data.columns
    if column.isdigit()
]

global_sales = data[year_columns].sum(
    skipna=True
)

# Create a DataFrame
trend_data = global_sales.reset_index()

trend_data.columns = ["year", "total_ev_sales"]

trend_data["year"] = trend_data["year"].astype(int)

# Calculate yearly percentage growth
trend_data["growth_percentage"] = (
    trend_data["total_ev_sales"].pct_change() * 100
)

print("GLOBAL EV SALES TRENDS")

print("\n", trend_data.to_string(index=False))

# Identify the year with the highest sales
highest_year = trend_data.loc[
    trend_data["total_ev_sales"].idxmax()
]

print("\nYEAR WITH HIGHEST EV SALES")
print(highest_year)

# Save results
output_file = PROCESSED_DIR / "global_ev_trends.csv"

trend_data.to_csv(output_file, index=False)

print("\nSaved:", output_file)
