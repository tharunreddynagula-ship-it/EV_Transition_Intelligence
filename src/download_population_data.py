
import pandas as pd
import json
from urllib.request import urlopen, Request
from pathlib import Path

url = (
    "https://api.worldbank.org/v2/country/all/indicator/"
    "SP.POP.TOTL?date=2010:2025&format=json&per_page=20000"
)

print("Downloading World Bank population data...")

request = Request(url, headers={"User-Agent": "Mozilla/5.0"})

with urlopen(request, timeout=60) as response:
    api_data = json.loads(response.read().decode("utf-8"))

# The World Bank API returns [metadata, records]
records = api_data[1]

population = pd.json_normalize(records)

population = population[
    ["country.value", "countryiso3code", "date", "value"]
].copy()

population.columns = [
    "country",
    "country_code",
    "year",
    "population"
]

population["year"] = population["year"].astype(int)

# Remove aggregate records without a country code
population = population.dropna(subset=["country_code"])

output = Path("DATA/EXTERNAL/world_bank_population.csv")
population.to_csv(output, index=False)

print("\nDOWNLOAD COMPLETE")
print("Shape:", population.shape)
print("Countries:", population["country"].nunique())
print("Year range:", population["year"].min(), "-", population["year"].max())
print("Missing population values:", population["population"].isna().sum())

print("\nSample:")
print(population.head().to_string(index=False))

print("\nSaved to:", output)
