
import pandas as pd
from pathlib import Path

# Step 1: Find project folders
PROJECT_DIR = Path(__file__).resolve().parent.parent

RAW_DATA_DIR = PROJECT_DIR / "DATA" / "RAW"
PROCESSED_DATA_DIR = PROJECT_DIR / "DATA" / "PROCESSED"

# Step 2: Create processed folder if needed
PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

# Step 3: Open the original IEA Excel file
file_path = RAW_DATA_DIR / "iea_global_ev_data.xlsx"

data = pd.read_excel(
    file_path,
    sheet_name="EV sales countries",
    header=7
)

# Step 4: Remove completely empty columns
data = data.dropna(axis=1, how="all")

# Step 5: Remove empty country rows
data = data.dropna(subset=["region_country"])

# Step 6: Separate World from individual countries
world_data = data[
    data["region_country"] == "World"
].copy()

country_data = data[
    data["region_country"] != "World"
].copy()

# Step 7: Save both datasets
country_file = PROCESSED_DATA_DIR / "ev_sales_by_country.csv"
world_file = PROCESSED_DATA_DIR / "ev_sales_world.csv"

country_data.to_csv(country_file, index=False)
world_data.to_csv(world_file, index=False)

# Step 8: Display results
print("EV SALES DATA PROCESSED SUCCESSFULLY!")

print("\nCountry dataset size:", country_data.shape)
print("World dataset size:", world_data.shape)

print("\nCountry data saved at:", country_file)
print("World data saved at:", world_file)
