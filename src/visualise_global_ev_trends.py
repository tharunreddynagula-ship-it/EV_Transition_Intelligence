
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DIR = PROJECT_DIR / "DATA" / "PROCESSED"
REPORTS_DIR = PROJECT_DIR / "reports"

# Load global EV trends
data = pd.read_csv(
    PROCESSED_DIR / "global_ev_trends.csv"
)

# Convert EV sales into millions
data["total_ev_sales_millions"] = (
    data["total_ev_sales"] / 1_000_000
)

# Create line chart
plt.figure(figsize=(12, 6))

plt.plot(
    data["year"],
    data["total_ev_sales_millions"],
    marker="o",
    linewidth=2
)

plt.title(
    "Total EV Sales Across 61 Countries/Economies (2010–2025)"
)

plt.xlabel("Year")
plt.ylabel("Total EV Sales (Millions)")

plt.grid(True, alpha=0.3)

plt.xticks(data["year"], rotation=45)

plt.tight_layout()

# Save chart
output_file = REPORTS_DIR / "global_ev_sales_trend.png"

plt.savefig(output_file, dpi=300)

plt.show()

print("Chart saved:", output_file)
