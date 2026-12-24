
import pandas as pd
import requests
from pathlib import Path

# Find the main project folder
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Create the external data folder path
DATA_DIR = PROJECT_DIR / "DATA" / "EXTERNAL"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# World Bank GDP per capita indicator
indicator = "NY.GDP.PCAP.CD"

# World Bank API URL
url = (
    f"https://api.worldbank.org/v2/country/all/indicator/{indicator}"
    "?date=2010:2025&format=json&per_page=20000"
)

# Download data from the API
response = requests.get(url, timeout=60)
response.raise_for_status()

# Convert API response into JSON
result = response.json()

# Check whether data was returned
if len(result) < 2 or result[1] is None:
    raise ValueError("No GDP data was returned by the World Bank API.")

# Convert the records into a DataFrame
data = pd.json_normalize(result[1])

# Keep useful columns
data = data[[
    "country.value",
    "countryiso3code",
    "date",
    "value"
]]

# Rename columns
data = data.rename(columns={
    "country.value": "country",
    "countryiso3code": "country_code",
    "date": "year",
    "value": "gdp_per_capita"
})

# Convert year to integer
data["year"] = data["year"].astype(int)

# Save the downloaded data
output_path = DATA_DIR / "world_bank_gdp_per_capita.csv"
data.to_csv(output_path, index=False)

# Display results
print("GDP DATA DOWNLOADED SUCCESSFULLY!")
print("\nFirst 10 records:")
print(data.head(10).to_string(index=False))

print("\nDataset dimensions:", data.shape)
print("\nMissing GDP values:", data["gdp_per_capita"].isnull().sum())
print("\nFile saved at:", output_path)
