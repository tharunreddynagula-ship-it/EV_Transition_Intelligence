
import pandas as pd

# Load original population data
df = pd.read_csv("DATA/EXTERNAL/world_bank_population.csv")

print("ORIGINAL SHAPE:", df.shape)

# Keep records with valid country codes
clean = df.dropna(subset=["country_code"]).copy()

# Check data quality
print("\nCLEANED SHAPE:", clean.shape)
print("Unique countries:", clean["country_code"].nunique())

print(
    "Duplicate country-year records:",
    clean.duplicated(["country_code", "year"]).sum()
)

print("\nMissing values:")
print(clean.isna().sum())

# Save cleaned dataset
clean.to_csv(
    "DATA/EXTERNAL/world_bank_population_clean.csv",
    index=False
)

print("\nClean population dataset saved successfully.")
