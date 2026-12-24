
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_DIR / "DATA" / "PROCESSED"

data = pd.read_csv(
    PROCESSED_DIR / "ev_sales_gdp_merged.csv"
)

# Remove rows with missing values
clean_data = data.dropna(
    subset=["ev_sales", "gdp_per_capita"]
)

# Calculate correlation separately for each country
country_correlations = (
    clean_data.groupby("country")
    .apply(
        lambda group: group["ev_sales"].corr(
            group["gdp_per_capita"]
        ),
        include_groups=False
    )
    .reset_index(name="correlation")
)

# Sort countries by correlation
country_correlations = country_correlations.sort_values(
    "correlation",
    ascending=False
)

print("COUNTRY-WISE EV SALES AND GDP CORRELATION")

print("\nCountries analysed:", len(country_correlations))

print("\nTop 10 positive correlations:")
print(country_correlations.head(10).to_string(index=False))

print("\nTop 10 negative correlations:")
print(country_correlations.tail(10).to_string(index=False))


# Summarise correlation patterns

positive = (country_correlations["correlation"] > 0.1).sum()

negative = (country_correlations["correlation"] < -0.1).sum()

weak = (
    (country_correlations["correlation"] >= -0.1) &
    (country_correlations["correlation"] <= 0.1)
).sum()

print("\nCORRELATION SUMMARY")

print("Positive correlations:", positive)
print("Negative correlations:", negative)
print("Near-zero correlations:", weak)

print("\nAverage country-wise correlation:")
print(round(country_correlations["correlation"].mean(), 3))
