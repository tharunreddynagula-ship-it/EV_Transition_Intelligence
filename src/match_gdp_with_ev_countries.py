
import pandas as pd
from pathlib import Path

# Find the project folder
PROJECT_DIR = Path(__file__).resolve().parent.parent

# File locations
PROCESSED_DIR = PROJECT_DIR / "DATA" / "PROCESSED"
EXTERNAL_DIR = PROJECT_DIR / "DATA" / "EXTERNAL"

# Load IEA EV sales data
ev_data = pd.read_csv(
    PROCESSED_DIR / "ev_sales_by_country.csv"
)

# Load cleaned World Bank GDP data
gdp_data = pd.read_csv(
    EXTERNAL_DIR / "world_bank_gdp_per_capita_clean.csv"
)

# Country name mapping
country_mapping = {
    "Czech Republic": "Czechia",
    "Korea": "Korea, Rep.",
    "Russia": "Russian Federation",
    "Slovakia": "Slovak Republic",
    "USA": "United States"
}

# Standardise IEA country names
ev_data["country_match"] = (
    ev_data["region_country"].replace(country_mapping)
)

# Get unique country names
ev_countries = sorted(ev_data["country_match"].unique())
gdp_countries = sorted(gdp_data["country"].unique())

# Compare country names
matched = []
unmatched = []

for country in ev_countries:
    if country in gdp_countries:
        matched.append(country)
    else:
        unmatched.append(country)

print("COUNTRY MATCHING RESULTS")

print("\nIEA countries/economies:", len(ev_countries))
print("Matched after mapping:", len(matched))
print("Not matched:", len(unmatched))

print("\nMATCHED COUNTRIES")
for country in matched:
    print(country)

print("\nUNMATCHED COUNTRIES")
for country in unmatched:
    print(country)
