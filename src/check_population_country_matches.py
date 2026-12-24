
import pandas as pd

# Load EV target and cleaned population data
ev = pd.read_csv("DATA/PROCESSED/ev_sales_share.csv")
population = pd.read_csv(
    "DATA/EXTERNAL/world_bank_population_clean.csv"
)

# Apply the same country-name mappings used for GDP
country_mapping = {
    "Czech Republic": "Czechia",
    "Korea": "Korea, Rep.",
    "Russia": "Russian Federation",
    "Slovakia": "Slovak Republic",
    "USA": "United States"
}

ev_countries = set(ev["country"].replace(country_mapping).unique())
population_countries = set(population["country"].unique())

matched = sorted(ev_countries & population_countries)
unmatched = sorted(ev_countries - population_countries)

print("EV COUNTRIES:", len(ev_countries))
print("MATCHED COUNTRIES:", len(matched))
print("UNMATCHED COUNTRIES:", len(unmatched))

print("\nMATCHED COUNTRIES:")
print(matched)

print("\nUNMATCHED COUNTRIES:")
print(unmatched)
