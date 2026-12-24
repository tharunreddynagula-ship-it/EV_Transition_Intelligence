from pathlib import Path
import requests

# Project folders
PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = PROJECT_DIR / "DATA" / "RAW"

# Create the raw data folder if it doesn't exist
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

# Test the internet connection using a public dataset
url = "https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-codebook.csv"

file_path = RAW_DATA_DIR / "energy_codebook.csv"

try:
    print("Connecting to the data source...")

    response = requests.get(url, timeout=30)
    response.raise_for_status()

    file_path.write_bytes(response.content)

    print("Download successful!")
    print(f"File saved at: {file_path}")

except requests.RequestException as error:
    print("Download failed.")
    print(error)