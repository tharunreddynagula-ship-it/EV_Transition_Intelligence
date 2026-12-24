import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Find the project folder
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Locate the saved missing-values report
DATA_DIR = PROJECT_DIR / "DATA" / "PROCESSED"
file_path = DATA_DIR / "missing_values_by_country.csv"

# Load the report
data = pd.read_csv(file_path)

# Select the 15 countries/regions with the most missing values
top_15 = data.head(15).sort_values(
    by="missing_years",
    ascending=True
)

# Create a horizontal bar chart
plt.figure(figsize=(10, 7))
plt.barh(top_15["country"], top_15["missing_years"])

plt.title("Top 15 Countries/Regions with Missing EV Sales Data")
plt.xlabel("Number of Missing Years")
plt.ylabel("Country/Region")

plt.tight_layout()

# Save the chart
output_path = PROJECT_DIR / "reports" / "missing_values_chart.png"
plt.savefig(output_path, dpi=300, bbox_inches="tight")

print("Chart saved successfully!")
print("Location:", output_path)

# Display the chart
plt.show()