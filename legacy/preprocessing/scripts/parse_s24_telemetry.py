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
#  import os
# import csv
# from datetime import datetime, timedelta

# # Resolve absolute paths based on the script's location
# SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))

# RAW_FILE = os.path.join(PROJECT_ROOT, "data", "raw", "S24_celestrak_starlink_tle_raw.txt")
# OUTPUT_CSV = os.path.join(PROJECT_ROOT, "data", "raw", "celestrak_oisl_pointing_drift.csv")

# def parse_tle_epoch(epoch_str):
#     year = int("20" + epoch_str[:2]) if int(epoch_str[:2]) < 50 else int("19" + epoch_str[:2])
#     day_of_year = float(epoch_str[2:])
#     base_date = datetime(year, 1, 1)
#     return base_date + timedelta(days=day_of_year - 1)

# rows = []

# if not os.path.exists(RAW_FILE):
#     print(f"Error: Could not find raw TLE file at {RAW_FILE}")
#     exit(1)

# with open(RAW_FILE, "r", encoding="utf-8") as f:
#     lines = [line.strip() for line in f if line.strip()]

# idx = 0
# while idx < len(lines):
#     # Check if we are pointing at a 3-line block (Name, Line 1, Line 2)
#     if idx + 2 < len(lines) and lines[idx+1].startswith("1 ") and lines[idx+2].startswith("2 "):
#         sat_name = lines[idx]
#         line1 = lines[idx+1]
#         line2 = lines[idx+2]
#         idx += 3
#     # Check if it's a 2-line block without header name
#     elif idx + 1 < len(lines) and lines[idx].startswith("1 ") and lines[idx+1].startswith("2 "):
#         sat_name = "UNKNOWN_SAT"
#         line1 = lines[idx]
#         line2 = lines[idx+1]
#         idx += 2
#     else:
#         idx += 1
#         continue

#     try:
#         norad_id = line1[2:7].strip()
#         epoch_str = line1[18:32].strip()
#         mean_motion_dot = float(line1[33:43].strip())
        
#         inclination = float(line2[8:16].strip())
#         eccentricity = float("0." + line2[26:33].strip())
#         mean_motion = float(line2[52:63].strip())
        
#         epoch_dt = parse_tle_epoch(epoch_str)
        
#         # Calculate derived pointing error in microradians based on drag/drift rates
#         pointing_error_urad = round(abs(mean_motion_dot) * 1e7 + (eccentricity * 1000), 2)
#         oisl_snr_db = round(18.5 - (pointing_error_urad / 8.0), 2)
        
#         if pointing_error_urad < 15.0:
#             status = "NOMINAL"
#         elif pointing_error_urad < 50.0:
#             status = "WARNING_POINTING_DRIFT"
#         else:
#             status = "CRITICAL_OISL_DEGRADED"

#         rows.append({
#             "timestamp_utc": epoch_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
#             "sat_id": f"NORAD-{norad_id}",
#             "sat_name": sat_name,
#             "pointing_error_urad": pointing_error_urad,
#             "oisl_snr_db": oisl_snr_db,
#             "inclination_deg": inclination,
#             "mean_motion_rev_day": mean_motion,
#             "status": status
#         })
#     except Exception as e:
#         continue

# if rows:
#     os.makedirs(os.path.dirname(OUTPUT_CSV), exist_ok=True)
#     with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
#         writer = csv.DictWriter(f, fieldnames=rows[0].keys())
#         writer.writeheader()
#         writer.writerows(rows)
#     print(f"Successfully processed {len(rows)} TLE records into:\n{OUTPUT_CSV}")
# else:
#     print("No valid TLE records were matched. Please check the file contents.")