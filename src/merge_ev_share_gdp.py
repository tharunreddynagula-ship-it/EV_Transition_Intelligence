
import pandas as pd

# 1. Load the EV target and GDP datasets
ev = pd.read_csv("DATA/PROCESSED/ev_sales_share.csv")
gdp = pd.read_csv("DATA/EXTERNAL/world_bank_gdp_per_capita_clean.csv")

# 2. Standardise country names
country_mapping = {
    "Czech Republic": "Czechia",
    "Korea": "Korea, Rep.",
    "Russia": "Russian Federation",
    "Slovakia": "Slovak Republic",
    "USA": "United States"
}

ev["gdp_country"] = ev["country"].replace(country_mapping)

# 3. Merge using country and year
merged = ev.merge(
    gdp[["country", "year", "gdp_per_capita"]],
    left_on=["gdp_country", "year"],
    right_on=["country", "year"],
    how="left",
    indicator=True
)

# 4. Check merge results
print("MERGED DATASET SHAPE:", merged.shape)
print("\nMERGE STATUS:")
print(merged["_merge"].value_counts().to_string())

print("\nMISSING GDP VALUES:", merged["gdp_per_capita"].isna().sum())

print("\nCOUNTRIES WITHOUT ANY GDP MATCH:")
print(
    merged.loc[merged["_merge"] == "left_only", "gdp_country"]
    .drop_duplicates()
    .to_list()
)

# 5. Remove temporary merge columns
merged = merged.drop(columns=["gdp_country", "country_y", "_merge"])
merged = merged.rename(columns={"country_x": "country"})

# 6. Save the merged dataset
merged.to_csv("DATA/PROCESSED/ev_sales_share_gdp.csv", index=False)

print("\nFINAL DATASET:")
print(merged.shape)
print(merged.head(10).to_string(index=False))
print("\nSaved: DATA/PROCESSED/ev_sales_share_gdp.csv")
