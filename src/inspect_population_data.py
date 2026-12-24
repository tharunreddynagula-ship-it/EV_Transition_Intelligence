
import pandas as pd

df = pd.read_csv("DATA/EXTERNAL/world_bank_population.csv")

print("DATASET SHAPE:", df.shape)

print("\nDATA TYPES:")
print(df.dtypes)

print("\nDUPLICATE COUNTRY-YEAR RECORDS:")
print(df.duplicated(["country_code", "year"]).sum())

print("\nMISSING VALUES:")
print(df.isna().sum())

print("\nCOUNTRY CODE CHECK:")
print("Missing country codes:", df["country_code"].isna().sum())
print("Unique country codes:", df["country_code"].nunique())

print("\nYEAR COVERAGE:")
print(df.groupby("year").size().to_string())

print("\nLAST 10 RECORDS:")
print(df.tail(10).to_string(index=False))
