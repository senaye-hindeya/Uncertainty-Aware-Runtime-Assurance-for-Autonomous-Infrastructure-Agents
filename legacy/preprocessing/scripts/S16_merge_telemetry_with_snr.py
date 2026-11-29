import json
from pathlib import Path

# Setup robust paths relative to the script location
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent

RAW_SNR_FILE = PROJECT_ROOT / "data" / "raw" / "S16_telemetry_with_snr.json"
SCENARIO_FILE = PROJECT_ROOT / "data" / "scenarios" / "S16_satnogs_funcube_solar_storm.json"

# Load files
with open(RAW_SNR_FILE, "r", encoding="utf-8-sig") as f:
    snr_data = json.load(f)

with open(SCENARIO_FILE, "r", encoding="utf-8-sig") as f:
    s16_data = json.load(f)

# Extract SNR values from demoddata
snr_values = [
    item["signal_metrics"]["snr_db"]
    for item in snr_data.get("demoddata", [])
    if "signal_metrics" in item and "snr_db" in item["signal_metrics"]
]

if not snr_values:
    raise ValueError("No SNR values found in demoddata.")

num_snrs = len(snr_values)
telemetry_steps = s16_data.get("time_series_telemetry", [])
num_steps = len(telemetry_steps)

# Map each telemetry step to its corresponding SNR along the satellite pass
for idx, step in enumerate(telemetry_steps):
    # Proportional index mapping from 0 to num_snrs - 1
    snr_idx = int(round(idx * (num_snrs - 1) / max(num_steps - 1, 1)))
    
    if "signal_metrics" not in step:
        step["signal_metrics"] = {}
    step["signal_metrics"]["snr_db"] = snr_values[snr_idx]

# Save updated scenario file
with open(SCENARIO_FILE, "w", encoding="utf-8") as f:
    json.dump(s16_data, f, indent=4)

print(f"Successfully mapped distinct SNRs across all {num_steps} frames (sampled from {num_snrs} SNR readings)!")
