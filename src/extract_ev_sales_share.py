
import pandas as pd

# 1. Load the original IEA dataset
input_file = "DATA/RAW/iea_global_ev_data.xlsx"

df = pd.read_excel(
    input_file,
    sheet_name="GEVO_EV_2026"
)

# 2. Select historical EV sales share for cars
data = df[
    (df["parameter"] == "EV sales share")
    & (df["category"] == "Historical")
    & (df["mode"] == "Cars")
    & (df["Aggregate group"].isin(["Other", "Projection_country"]))
].copy()

# 3. Keep only the modelling columns
data = data[
    ["region_country", "year", "value"]
].copy()

# 4. Rename columns
data.rename(
    columns={
        "region_country": "country",
        "value": "ev_sales_share"
    },
    inplace=True
)

# 5. Sort records
data.sort_values(
    by=["country", "year"],
    inplace=True
)

# 6. Validate the extracted dataset
assert data["country"].nunique() == 61
assert data.duplicated(["country", "year"]).sum() == 0
assert data["ev_sales_share"].notna().all()

# 7. Save the processed dataset
output_file = "DATA/PROCESSED/ev_sales_share.csv"

data.to_csv(output_file, index=False)

# 8. Display validation results
print("EV SALES SHARE DATASET CREATED")
print("--------------------------------")
print("Shape:", data.shape)
print("Countries:", data["country"].nunique())
print("Years:", data["year"].min(), "-", data["year"].max())
print("Missing values:", data.isna().sum().sum())
print("Duplicate country-year records:",
      data.duplicated(["country", "year"]).sum())

print("\nFirst 10 records:")
print(data.head(10).to_string(index=False))

print("\nSaved to:", output_file)
