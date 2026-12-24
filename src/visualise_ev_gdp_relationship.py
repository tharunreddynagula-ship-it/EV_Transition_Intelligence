
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DIR = PROJECT_DIR / "DATA" / "PROCESSED"
REPORTS_DIR = PROJECT_DIR / "reports"

# Load merged dataset
data = pd.read_csv(
    PROCESSED_DIR / "ev_sales_gdp_merged.csv"
)

# Remove rows with missing or non-positive values
plot_data = data.dropna(
    subset=["ev_sales", "gdp_per_capita"]
)

plot_data = plot_data[
    (plot_data["ev_sales"] > 0) &
    (plot_data["gdp_per_capita"] > 0)
]

# Create scatter plot
plt.figure(figsize=(12, 8))

plt.scatter(
    plot_data["gdp_per_capita"],
    plot_data["ev_sales"],
    alpha=0.6,
    s=45,
    edgecolors="none"
)

# Apply logarithmic scales
plt.xscale("log")
plt.yscale("log")

# Titles and labels
plt.title(
    "EV Sales vs GDP Per Capita (2010–2025)",
    fontsize=15,
    pad=15
)

plt.xlabel(
    "GDP Per Capita (Current US$, logarithmic scale)",
    fontsize=11
)

plt.ylabel(
    "Annual EV Sales (vehicles, logarithmic scale)",
    fontsize=11
)

plt.grid(True, which="major", alpha=0.3)
plt.grid(True, which="minor", alpha=0.12)

# Add explanatory note
plt.figtext(
    0.5,
    0.01,
    "Each point represents one country-year observation. "
    "The chart shows association, not causation.",
    ha="center",
    fontsize=9
)

plt.tight_layout(rect=[0, 0.04, 1, 1])

# Save chart
output_file = REPORTS_DIR / "ev_sales_vs_gdp.png"

plt.savefig(output_file, dpi=300, bbox_inches="tight")

plt.show()

print("Chart saved:", output_file)
print("Observations plotted:", len(plot_data))
