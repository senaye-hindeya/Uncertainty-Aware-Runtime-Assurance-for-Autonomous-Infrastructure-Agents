import pandas as pd
import requests

# Set your API Key and parameters
API_KEY = "H3BkmMNxjrJs0bdI7U1ZlEDhSje4gJVD05TTbUJ1"  # Replace with your EIA key
url = "https://api.eia.gov/v2/electricity/rto/region-data/data/"

params = {
    "api_key": API_KEY,
    "frequency": "hourly",
    "data[0]": "value",
    "facets[respondent][]": "ERCO",  # Filter strictly for ERCOT (Texas)
    "start": "2021-02-13T00",
    "end": "2021-02-17T00",
    "sort[0][column]": "period",
    "sort[0][direction]": "asc",
}

# 1. Fetch data directly from the URL
response = requests.get(url, params=params)
data = response.json()

# 2. Extract records
records = data["response"]["data"]

# 3. Filter and structure the records
ercot_rows = []
for r in records:
    ercot_rows.append(
        {
            "timestamp_utc": r.get("period"),
            "code": r.get("type"),  # 'D' = Demand, 'NG' = Net Generation
            "value_mwh": float(r.get("value", 0)),
        }
    )

# 4. Transform into a DataFrame and Pivot
df = pd.DataFrame(ercot_rows)
pivot_df = df.pivot(
    index="timestamp_utc", columns="code", values="value_mwh"
).reset_index()
pivot_df = pivot_df.rename(
    columns={"D": "demand_mwh", "NG": "net_generation_mwh", "DF": "forecast_mwh"}
)

# 5. Calculate Power Deficit
pivot_df["power_deficit_mwh"] = (
    pivot_df["demand_mwh"] - pivot_df["net_generation_mwh"]
)

# 6. Save directly to your desired location
output_path = "../data/processed/ercot_power_telemetry.csv"
pivot_df.to_csv(output_path, index=False)
print(f"Successfully processed grid data and saved to: {output_path}")