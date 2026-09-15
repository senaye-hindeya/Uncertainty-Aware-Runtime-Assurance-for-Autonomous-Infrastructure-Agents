import os
import requests
import pandas as pd

# List of NORAD IDs from the Feb 2022 launch to test
norad_candidates = [51480, 51446, 51447]

found_df = None
winning_id = None

for norad_id in norad_candidates:
    url = f"https://celestrak.org/NORAD/archives/request.php?CATNR={norad_id}&START=2022-02-03&END=2022-02-08&FORMAT=CSV"
    
    try:
        df = pd.read_csv(url)
        # Check if the returned DataFrame has rows
        if not df.empty and "EPOCH" in df.columns:
            print(f"Found valid data for NORAD ID: {norad_id}")
            found_df = df
            winning_id = norad_id
            break  # Stop iterating once valid data is retrieved
        else:
            print(f"NORAD ID {norad_id}: Empty or no data returned.")
    except Exception as e:
        print(f"NORAD ID {norad_id}: Request failed - {e}")

if found_df is not None:
    # Save the successful result to data/raw/
    output_dir = os.path.abspath(
        os.path.join(os.path.dirname(__file__ if '__file__' in globals() else '.'), "..", "data", "raw")
    )
    os.makedirs(output_dir, exist_ok=True)
    
    file_path = os.path.join(output_dir, f"starlink_storm_{winning_id}.csv")
    found_df.to_csv(file_path, index=False)
    print(f"Saved {len(found_df)} rows to {file_path}")
else:
    print("No valid data found for any of the provided NORAD IDs.")