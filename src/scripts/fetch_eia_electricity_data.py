# fetch_eia_electricity_data.py

import os
import sys
import requests
import pandas as pd

# 1. API Endpoint and Parameters
API_KEY = "H3BkmMNxjrJs0bdI7U1ZlEDhSje4gJVD05TTbUJ1"
START_DATE = "2021-02-13T00"
END_DATE = "2021-02-17T23"
RESPONDENT = "ERCO"  # e.g., ERCO for Texas, CISO for California

URL = (
    f"https://api.eia.gov/v2/electricity/rto/region-data/data/?"
    f"api_key={API_KEY}&"
    f"frequency=hourly&"
    f"data[0]=value&"
    f"facets[respondent][]={RESPONDENT}&"
    f"start={START_DATE}&"
    f"end={END_DATE}&"
    f"sort[0][column]=period&"
    f"sort[0][direction]=asc&"
    f"length=5000"
)

def fetch_and_save_data():
    print("Fetching data from EIA API...")
    response = requests.get(URL)
    
    if response.status_code != 200:
        print(f"Failed to retrieve data. HTTP Status: {response.status_code}")
        sys.exit(1)
        
    json_payload = response.json()
    
    # 2. Extract nested data
    records = json_payload.get("response", {}).get("data", [])
    if not records:
        print("No records returned from the API.")
        return

    df = pd.DataFrame(records)
    
    # 3. Save to data/raw/
    output_dir = os.path.join("data", "raw")
    os.makedirs(output_dir, exist_ok=True)
    
    output_file = os.path.join(output_dir, "eia_electricity_data.csv")
    df.to_csv(output_file, index=False)
    
    print(f"Successfully downloaded {len(df)} rows and saved to: {output_file}")

if __name__ == "__main__":
    fetch_and_save_data()