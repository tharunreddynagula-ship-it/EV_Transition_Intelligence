
import pandas as pd

# Load datasets
ev_gdp = pd.read_csv(
    "DATA/PROCESSED/ev_sales_share_gdp.csv"
)

population = pd.read_csv(
    "DATA/EXTERNAL/world_bank_population_clean.csv"
)

# Standardise country names for matching
country_mapping = {
    "Czech Republic": "Czechia",
    "Korea": "Korea, Rep.",
    "Russia": "Russian Federation",
    "Slovakia": "Slovak Republic",
    "USA": "United States"
}

ev_gdp["population_country"] = (
    ev_gdp["country"].replace(country_mapping)
)

# Merge population using standardised country names and year
merged = ev_gdp.merge(
    population[["country", "year", "population"]],
    left_on=["population_country", "year"],
    right_on=["country", "year"],
    how="left",
    indicator=True
)

print("MERGED DATASET SHAPE:", merged.shape)

print("\nMERGE STATUS:")
print(merged["_merge"].value_counts())

print("\nMISSING VALUES:")
print(merged[["ev_sales_share", "gdp_per_capita", "population"]].isna().sum())

print("\nCOUNTRIES WITHOUT POPULATION MATCH:")
print(
    merged.loc[merged["_merge"] == "left_only", "population_country"]
    .drop_duplicates()
    .to_list()
)

# Remove temporary columns
merged = merged.drop(
    columns=["population_country", "country_y", "_merge"]
)

merged = merged.rename(columns={"country_x": "country"})

# Save final dataset
merged.to_csv(
    "DATA/PROCESSED/ev_sales_share_gdp_population.csv",
    index=False
)

print("\nFINAL DATASET:")
print(merged.head().to_string(index=False))
print("\nSaved successfully.")
