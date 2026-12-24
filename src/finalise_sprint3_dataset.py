
import pandas as pd
from pathlib import Path

# ============================================================
# SPRINT 3 - STEP 2
# FINAL DATA INTEGRATION AND VALIDATION
# ============================================================

PROCESSED = Path("DATA/PROCESSED")
EXTERNAL = Path("DATA/EXTERNAL")
RAW = Path("DATA/RAW")
REPORTS = Path("reports")

REPORTS.mkdir(exist_ok=True)

# ------------------------------------------------------------
# 1. LOAD EXISTING DATASETS
# ------------------------------------------------------------

print("\n1. LOADING DATASETS")

ev = pd.read_csv(PROCESSED / "ev_sales_share.csv")
gdp = pd.read_csv(EXTERNAL / "world_bank_gdp_per_capita_clean.csv")
population = pd.read_csv(EXTERNAL / "world_bank_population_clean.csv")

print("EV target:", ev.shape)
print("GDP:", gdp.shape)
print("Population:", population.shape)

# ------------------------------------------------------------
# 2. STANDARDISE COUNTRY NAMES
# ------------------------------------------------------------

country_mapping = {
    "Czech Republic": "Czechia",
    "Korea": "Korea, Rep.",
    "Russia": "Russian Federation",
    "Slovakia": "Slovak Republic",
    "USA": "United States"
}

ev["standard_country"] = ev["country"].replace(country_mapping)

# ------------------------------------------------------------
# 3. MERGE GDP
# ------------------------------------------------------------

print("\n2. MERGING GDP")

gdp_merge = ev.merge(
    gdp[["country", "year", "gdp_per_capita"]],
    left_on=["standard_country", "year"],
    right_on=["country", "year"],
    how="left",
    indicator=True
)

print("GDP merge results:")
print(gdp_merge["_merge"].value_counts())

gdp_unmatched = gdp_merge.loc[
    gdp_merge["_merge"] == "left_only",
    "standard_country"
].drop_duplicates().tolist()

gdp_merge = gdp_merge.drop(
    columns=["country_y", "_merge"]
)

gdp_merge = gdp_merge.rename(
    columns={"country_x": "country"}
)

# ------------------------------------------------------------
# 4. MERGE POPULATION
# ------------------------------------------------------------

print("\n3. MERGING POPULATION")

population_merge = gdp_merge.merge(
    population[["country", "year", "population"]],
    left_on=["standard_country", "year"],
    right_on=["country", "year"],
    how="left",
    indicator=True
)

print("Population merge results:")
print(population_merge["_merge"].value_counts())

population_unmatched = population_merge.loc[
    population_merge["_merge"] == "left_only",
    "standard_country"
].drop_duplicates().tolist()

# Keep original IEA country names
final_data = population_merge.drop(
    columns=["country_y", "standard_country", "_merge"]
)

final_data = final_data.rename(
    columns={"country_x": "country"}
)

# ------------------------------------------------------------
# 5. VALIDATE MAIN MODELLING DATASET
# ------------------------------------------------------------

print("\n4. VALIDATING MAIN DATASET")

print("Shape:", final_data.shape)
print("Countries:", final_data["country"].nunique())
print("Year range:", final_data["year"].min(), "-", final_data["year"].max())

print("\nMissing values:")
print(final_data.isna().sum())

duplicates = final_data.duplicated(
    ["country", "year"]
).sum()

print("\nDuplicate country-year records:", duplicates)

print("\nUnmatched GDP countries:", gdp_unmatched)
print("Unmatched population countries:", population_unmatched)

assert duplicates == 0, "Duplicate country-year records found!"
assert len(final_data) == len(ev), "Unexpected change in row count!"
assert not population_unmatched, "Population country matching failed!"

# Save final dataset
main_output = PROCESSED / "final_modelling_dataset.csv"
final_data.to_csv(main_output, index=False)

print("\nSaved:", main_output)

# ------------------------------------------------------------
# 6. EXTRACT CHARGING INFRASTRUCTURE
# ------------------------------------------------------------

print("\n5. ASSESSING CHARGING INFRASTRUCTURE")

workbook = RAW / "iea_global_ev_data.xlsx"

iea = pd.read_excel(
    workbook,
    sheet_name="GEVO_EV_2026"
)

charging = iea[
    (iea["parameter"] == "EV charging points")
    & (iea["category"] == "Historical")
    & (iea["mode"] == "EVSE")
    & (iea["Aggregate group"].isin(["Other", "Projection_country"]))
].copy()

charging = charging[
    [
        "region_country",
        "year",
        "powertrain",
        "value",
        "unit"
    ]
].copy()

charging = charging.rename(
    columns={"region_country": "country"}
)

# Keep only countries in the EV target dataset
ev_countries = set(ev["country"].unique())

charging = charging[
    charging["country"].isin(ev_countries)
].copy()

print("Charging records:", charging.shape)
print("Countries with charging data:", charging["country"].nunique())

# ------------------------------------------------------------
# 7. CHECK CHARGING CATEGORY DUPLICATES
# ------------------------------------------------------------

charging_duplicates = charging.duplicated(
    ["country", "year", "powertrain"]
).sum()

print(
    "Duplicate country-year-category records:",
    charging_duplicates
)

if charging_duplicates > 0:
    raise ValueError(
        "Duplicate charging category records found. "
        "Investigate before pivoting."
    )

# ------------------------------------------------------------
# 8. PIVOT CHARGING CATEGORIES
# ------------------------------------------------------------

charging_wide = charging.pivot(
    index=["country", "year"],
    columns="powertrain",
    values="value"
).reset_index()

charging_wide.columns.name = None

charging_output = PROCESSED / "charging_points_by_category.csv"
charging_wide.to_csv(charging_output, index=False)

print("\nCharging category columns:")
print(charging_wide.columns.tolist())

print("Saved:", charging_output)

# ------------------------------------------------------------
# 9. CHARGING COVERAGE REPORT
# ------------------------------------------------------------

category_columns = [
    col for col in charging_wide.columns
    if col not in ["country", "year"]
]

coverage = []

for category in category_columns:
    category_data = charging_wide[
        ["country", "year", category]
    ]

    coverage.append({
        "category": category,
        "observations": category_data[category].notna().sum(),
        "countries": category_data.loc[
            category_data[category].notna(), "country"
        ].nunique(),
        "first_year": category_data.loc[
            category_data[category].notna(), "year"
        ].min(),
        "last_year": category_data.loc[
            category_data[category].notna(), "year"
        ].max(),
        "missing_values": category_data[category].isna().sum()
    })

coverage_df = pd.DataFrame(coverage)

coverage_output = REPORTS / "charging_infrastructure_coverage.csv"
coverage_df.to_csv(coverage_output, index=False)

print("\nCharging coverage:")
print(coverage_df.to_string(index=False))

# ------------------------------------------------------------
# 10. COUNTRY AND YEAR COVERAGE
# ------------------------------------------------------------

charging_country_coverage = pd.DataFrame({
    "country": sorted(ev_countries)
})

charging_country_coverage["has_charging_data"] = (
    charging_country_coverage["country"].isin(
        charging_wide["country"].unique()
    )
)

charging_country_coverage["charging_years"] = (
    charging_country_coverage["country"].map(
        charging_wide.groupby("country")["year"].nunique()
    ).fillna(0).astype(int)
)

country_coverage_output = (
    REPORTS / "charging_country_coverage.csv"
)

charging_country_coverage.to_csv(
    country_coverage_output,
    index=False
)

print("\nCountries with charging data:")
print(
    charging_country_coverage["has_charging_data"].value_counts()
)

# ------------------------------------------------------------
# 11. CREATE DATA QUALITY SUMMARY
# ------------------------------------------------------------

quality = pd.DataFrame({
    "check": [
        "Total observations",
        "Unique countries",
        "First year",
        "Last year",
        "Duplicate country-year records",
        "Missing EV sales share",
        "Missing GDP per capita",
        "Missing population",
        "Unmatched GDP countries",
        "Unmatched population countries",
        "Countries with charging data"
    ],
    "result": [
        len(final_data),
        final_data["country"].nunique(),
        final_data["year"].min(),
        final_data["year"].max(),
        duplicates,
        final_data["ev_sales_share"].isna().sum(),
        final_data["gdp_per_capita"].isna().sum(),
        final_data["population"].isna().sum(),
        len(gdp_unmatched),
        len(population_unmatched),
        charging_wide["country"].nunique()
    ]
})

quality_output = REPORTS / "sprint3_data_quality_summary.csv"
quality.to_csv(quality_output, index=False)

print("\nDATA QUALITY SUMMARY")
print(quality.to_string(index=False))

print("\n================================================")
print("SPRINT 3 STEP 2 DATA PROCESSING COMPLETED")
print("================================================")
print("Main dataset:", main_output)
print("Charging dataset:", charging_output)
print("Charging coverage:", coverage_output)
print("Country coverage:", country_coverage_output)
print("Quality report:", quality_output)
