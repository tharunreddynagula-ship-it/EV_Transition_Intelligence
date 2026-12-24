
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from matplotlib.ticker import FuncFormatter

# Project folders
PROJECT_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_DIR / "DATA" / "PROCESSED"
REPORTS_DIR = PROJECT_DIR / "reports"

# Load EV sales dataset
data = pd.read_csv(
    PROCESSED_DIR / "ev_sales_by_country.csv"
)

# Select country and 2025 sales
top_countries = data[
    ["region_country", "2025"]
].copy()

# Remove countries with missing 2025 sales
top_countries = top_countries.dropna(
    subset=["2025"]
)

# Sort and select the top 10
top_countries = top_countries.sort_values(
    by="2025",
    ascending=False
).head(10)

print("TOP 10 EV-SELLING COUNTRIES IN 2025")
print(top_countries.to_string(index=False))

# Create horizontal bar chart
plt.figure(figsize=(11, 7))

plt.barh(
    top_countries["region_country"],
    top_countries["2025"]
)

plt.title("Top 10 EV-Selling Countries in 2025")
plt.xlabel("EV Sales")
plt.gca().xaxis.set_major_formatter(
    FuncFormatter(lambda x, pos: f"{x / 1_000_000:.1f}M")
)

plt.xlabel("EV Sales (Millions)")
plt.ylabel("Country")

plt.gca().invert_yaxis()

plt.tight_layout()

# Save chart
output_file = REPORTS_DIR / "top_10_ev_countries_2025.png"

plt.savefig(output_file, dpi=300)

plt.show()

print("\nChart saved:", output_file)
