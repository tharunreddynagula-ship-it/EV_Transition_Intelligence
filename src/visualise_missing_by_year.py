import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Find the project folder
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Load the missing-values report
DATA_DIR = PROJECT_DIR / "DATA" / "PROCESSED"
file_path = DATA_DIR / "missing_values_by_year.csv"

data = pd.read_csv(file_path)

# Create a line chart
plt.figure(figsize=(10, 6))

plt.plot(
    data["year"],
    data["missing_percentage"],
    marker="o",
    linewidth=2
)

plt.title("Missing EV Sales Data by Year")
plt.xlabel("Year")
plt.ylabel("Missing Values (%)")

plt.xticks(data["year"], rotation=45)
plt.ylim(0, 100)
plt.grid(True, linestyle="--", alpha=0.5)

plt.tight_layout()

# Save the chart
output_path = PROJECT_DIR / "reports" / "missing_values_by_year.png"
plt.savefig(output_path, dpi=300, bbox_inches="tight")

print("Chart saved successfully!")
print("Location:", output_path)

# Display the chart
plt.show()