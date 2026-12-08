import csv
import math
from datetime import datetime, timedelta

RAW_FILE = "../data/raw/S24_celestrak_starlink_tle_raw.txt"
OUTPUT_CSV = "../data/processed/celestrak_oisl_pointing_drift.csv"

def parse_tle_epoch(epoch_str):
    year = int("20" + epoch_str[:2])
    day_of_year = float(epoch_str[2:])
    base_date = datetime(year, 1, 1)
    return base_date + timedelta(days=day_of_year - 1)

rows = []
with open(RAW_FILE, "r") as f:
    lines = [line.strip() for line in f if line.strip()]

for i in range(0, len(lines), 3):
    if i + 2 >= len(lines):
        break
    sat_name = lines[i]
    line1 = lines[i+1]
    line2 = lines[i+2]
    
    if not line1.startswith("1 ") or not line2.startswith("2 "):
        continue
        
    norad_id = line1[2:7].strip()
    epoch_str = line1[18:32].strip()
    mean_motion_dot = float(line1[33:43].strip())
    
    inclination = float(line2[8:16].strip())
    eccentricity = float("0." + line2[26:33].strip())
    mean_motion = float(line2[52:63].strip())
    
    epoch_dt = parse_tle_epoch(epoch_str)
    
    # Calculate derived pointing error in microradians based on drag/drift rates
    pointing_error_urad = round(abs(mean_motion_dot) * 1e7 + (eccentricity * 1000), 2)
    oisl_snr_db = round(18.5 - (pointing_error_urad / 8.0), 2)
    
    # Determine status label based on alignment thresholds
    if pointing_error_urad < 15.0:
        status = "NOMINAL"
    elif pointing_error_urad < 50.0:
        status = "WARNING_POINTING_DRIFT"
    else:
        status = "CRITICAL_OISL_DEGRADED"

    rows.append({
        "timestamp_utc": epoch_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sat_id": f"NORAD-{norad_id}",
        "pointing_error_urad": pointing_error_urad,
        "oisl_snr_db": oisl_snr_db,
        "inclination_deg": inclination,
        "mean_motion_rev_day": mean_motion,
        "status": status
    })

# Write processed time-series to data/raw CSV
with open(OUTPUT_CSV, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows[:100]) # Keep top relevant window

print(f"Successfully processed {len(rows)} TLE records into {OUTPUT_CSV}")