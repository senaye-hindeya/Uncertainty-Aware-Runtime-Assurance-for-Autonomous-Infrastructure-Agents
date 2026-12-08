import os
import pandas as pd

# Define paths relative to the project root
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
RAW_DIR = os.path.join(PROJECT_ROOT, "data", "raw")
PROCESSED_DIR = os.path.join(PROJECT_ROOT, "data", "processed")

os.makedirs(PROCESSED_DIR, exist_ok=True)

# Mapping of raw file names to scenario IDs and names
BGP_SCENARIOS = {
    "S01": "Code-Red-v2.ris.rrc04.updates.csv",
    "S02": "Japan-Earthquake.ris.rrc06.updates.csv",
    "S03": "Malaysian-Telecom.ris.rrc04.updates.csv",
    "S04": "Moscow-Blackout.ris.rrc05.updates.csv",
    "S05": "Slammer.ris.rrc04.updates.csv",
    "S06": "WannaCrypt.ris.rrc04.updates.csv",
    "S07": "AWS-Route-Leak.ris.rrc04.updates.csv"
}

def classify_status(row):
    """Assigns network status labels based on withdrawal rates and AS path length."""
    if row["n_withdrawals"] > 200 or row["max_as_path_length"] > 25:
        return "CRITICAL_ROUTE_INSTABILITY"
    elif row["n_withdrawals"] > 100 or row["max_as_path_length"] > 15:
        return "WARNING_ELEVATED_WITHDRAWALS"
    return "NOMINAL"

for scenario_id, filename in BGP_SCENARIOS.items():
    raw_path = os.path.join(RAW_DIR, filename)
    
    if not os.path.exists(raw_path):
        print(f"Skipping {scenario_id}: File not found at {raw_path}")
        continue

    # Load 24-column raw BGP data
    df = pd.read_csv(raw_path)
    
    # Select and rename core columns for scenario integration
    processed_df = pd.DataFrame({
        "timestamp_utc": pd.to_datetime(df["time"]).dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "max_as_path_length": df["max_as_path_length"],
        "avg_as_path_length": df["av_as_path_length"].round(2),
        "n_announcements": df["n_announcements"],
        "n_withdrawals": df["n_withdrawals"],
        "status": df.apply(classify_status, axis=1)
    })
    
    # Save output to data/processed/
    output_filename = f"{scenario_id}_processed_telemetry.csv"
    output_path = os.path.join(PROCESSED_DIR, output_filename)
    processed_df.to_csv(output_path, index=False)
    
    print(f"Successfully processed {scenario_id} ({filename}) -> {output_filename}")