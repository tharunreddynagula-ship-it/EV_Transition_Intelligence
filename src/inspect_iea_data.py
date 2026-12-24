
import pandas as pd
from pathlib import Path

# 1. Find the project folder
PROJECT_DIR = Path(__file__).resolve().parent.parent

# 2. Find the original IEA Excel file
file_path = PROJECT_DIR / "DATA" / "RAW" / "iea_global_ev_data.xlsx"

# 3. Read the sheet using row 8 as the headings
data = pd.read_excel(
    file_path,
    sheet_name="EV sales countries",
    header=7
)

# 4. Remove completely empty columns
data = data.dropna(axis=1, how="all")

# 5. Display the extracted data
print("\nIEA EV SALES DATA")

print("\nFirst 10 countries:")
print(data.head(10).to_string(index=False))

print("\nDataset dimensions:")
print(data.shape)

print("\nColumn names:")
print(data.columns.tolist())

print("\nLast 10 rows:")
print(data.tail(10).to_string(index=False))
# Inspect the Definitions sheet
definitions = pd.read_excel(
    PROJECT_DIR / "DATA" / "RAW" / "iea_global_ev_data.xlsx",
    sheet_name="Definitions"
)

print("\nIEA DATA DEFINITIONS")
print(definitions.to_string(index=False))
# Inspect the Notes sheet
notes = pd.read_excel(
    PROJECT_DIR / "DATA" / "RAW" / "iea_global_ev_data.xlsx",
    sheet_name="Notes"
)

print("\nIEA DATA NOTES")
print(notes.to_string(index=False))