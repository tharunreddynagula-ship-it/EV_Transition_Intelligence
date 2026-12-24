
import pandas as pd
from pathlib import Path

# Step 1: Find project folders
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "DATA" / "PROCESSED"

# Step 2: Load our existing EV sales dataset
file_path = DATA_DIR / "ev_sales_by_country.csv"
data = pd.read_csv(file_path)

# Step 3: Convert wide format into long format
long_data = data.melt(
    id_vars=["region_country"],
    var_name="year",
    value_name="ev_sales"
)

# Step 4: Rename the country column
long_data = long_data.rename(
    columns={"region_country": "country"}
)

# Step 5: Convert year into an integer
long_data["year"] = long_data["year"].astype(int)

# Step 6: Sort by country and year
long_data = long_data.sort_values(
    by=["country", "year"]
)

# Step 7: Save the transformed dataset
output_file = DATA_DIR / "ev_sales_long.csv"
long_data.to_csv(output_file, index=False)

# Step 8: Display results
print("DATA TRANSFORMATION SUCCESSFUL!")

print("\nFirst 10 rows:")
print(long_data.head(10).to_string(index=False))

print("\nDataset size:")
print(long_data.shape)

print("\nMissing EV sales values:")
print(long_data["ev_sales"].isnull().sum())

print("\nFile saved at:")
print(output_file)
