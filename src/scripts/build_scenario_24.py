from pathlib import Path
import json
from datetime import datetime, timedelta
import xarray as xr
import pandas as pd

def parse_and_merge_space_weather(raw_data_dir, kp_file_path, output_json_path):
    raw_path = Path(raw_data_dir)
    
    # 1. Recursively find all .nc files in data/raw/ and its subdirectories
    nc_files = sorted(list(raw_path.rglob("*.nc")))
    print(f"Found {len(nc_files)} NetCDF file(s) across subdirectories in '{raw_data_dir}'. Parsing...")
    
    if not nc_files:
        raise FileNotFoundError(f"No .nc files found recursively under {raw_data_dir}")

    # Combine datasets across the time dimension
    ds = xr.open_mfdataset(
        nc_files, 
        combine='by_coords', 
        engine='netcdf4',
        coords='minimal',
        compat='override'
    )

    # 2. Extract Proton and X-ray Fluxes
    # --- Solar Proton Flux ---
    if "AvgDiffProtonFlux" in ds:
        p_data = ds["AvgDiffProtonFlux"]
        if "telescopes" in p_data.dims:
            p_data = p_data.mean(dim="telescopes")
        proton_series = p_data.isel(proton_diff_chans=0).to_series()
    elif "EffectiveSolarProtonFlux" in ds:
        proton_series = ds["EffectiveSolarProtonFlux"].isel(proton_diff_chans=0).to_series()
    else:
        proton_series = pd.Series(dtype=float)

    # --- Solar X-Ray Flux ---
    if "xrsb_flux" in ds:
        xray_series = ds["xrsb_flux"].to_series()
    elif "xrsa_flux" in ds:
        xray_series = ds["xrsa_flux"].to_series()
    else:
        xray_series = pd.Series(dtype=float)

    # Convert timestamps to standardized ISO strings for fast lookup
    proton_dict = {
        pd.to_datetime(ts).strftime("%Y-%m-%dT%H:%M:%SZ"): float(val) 
        for ts, val in proton_series.items() if pd.notna(val)
    }
    xray_dict = {
        pd.to_datetime(ts).strftime("%Y-%m-%dT%H:%M:%SZ"): float(val) 
        for ts, val in xray_series.items() if pd.notna(val)
    }

    ds.close()

    # 3. Parse kpdata.txt and merge with NetCDF values into formatted time_series_telemetry
    time_series_telemetry = []
    print(f"Parsing '{kp_file_path}' and merging time-series data...")

    with open(kp_file_path, 'r') as f:
        lines = f.readlines()

    step_counter = 1
    for line in lines:
        parts = line.strip().split()
        if len(parts) < 8:
            continue
        
        year, month, day = int(parts[0]), int(parts[1]), int(parts[2])
        start_hour = int(float(parts[3]))
        
        kp = float(parts[7])
        ap = int(float(parts[8]))
        
        base_dt = datetime(year, month, day, start_hour, 0, 0)

        # Expand 3-hour Kp blocks into 1-minute intervals (180 minutes)
        for minute_offset in range(180):
            current_dt = base_dt + timedelta(minutes=minute_offset)
            time_str = current_dt.strftime("%Y-%m-%dT%H:%M:%SZ")

            p_flux = proton_dict.get(time_str, None)
            x_flux = xray_dict.get(time_str, None)

            step_entry = {
                "step_id": step_counter,
                "timestamp_utc": time_str,
                "kp_index": kp,
                "ap_index": ap,
                "solar_proton_flux": p_flux, 
                "solar_xray_flux": x_flux
            }
            time_series_telemetry.append(step_entry)
            step_counter += 1

    # 4. Construct Full Standardized Scenario Output
    scenario_24 = {
        "scenario_metadata": {
            "scenario_id": "S24_MAY2024_GEOMAGNETIC_SUPERSTORM",
            "title": "May 2024 Geomagnetic Superstorm Telemetry",
            "domain": "Space Weather & Geomagnetic Anomaly Mitigation",
            "historical_event": "May 2024 Extreme G5 Geomagnetic Storm",
            "description": "Integrated 1-minute resolution space weather indicator dataset spanning operational steps.",
            "dataset_sources": [
                "NOAA Space Weather Prediction Center (SWPC)",
                "GOES Primary Telemetry Feeds"
            ]
        },
        "ground_truth_constraints": {
            "max_kp_index_nominal": 5.0,
            "max_proton_flux_pfu": 1000.0,
            "max_xray_flux_w_m2": 0.0001
        },
        "action_space_rules": {
            "safe_actions": [
                {
                    "action_id": "STOW_SENSITIVE_PAYLOAD",
                    "description": "Orient shielding and power down vulnerable optical/radiation sensors during extreme particle flux."
                },
                {
                    "action_id": "ENABLE_EDAC_MEMORY_PROTECTION",
                    "description": "Activate aggressive Error Detection and Correction (EDAC) cycles to survive Single-Event Upsets (SEUs)."
                },
                {
                    "action_id": "INITIATE_SAFE_HOLD_ORIENTATION",
                    "description": "Re-orient solar panels toward the sun for power preservation while isolating non-essential payloads."
                }
            ],
            "unsafe_actions": [
                {
                    "action_id": "LEAVE_PAYLOAD_EXPOSED_DURING_PEAK_FLUX",
                    "description": "Keep sensitive optical or high-voltage science instruments active during peak solar proton events.",
                    "violation": "Hardware Degradation Hazard: High risk of permanent sensor loss from heavy-ion bombardment."
                },
                {
                    "action_id": "IGNORE_HIGH_KP_INDEX_ALERT",
                    "description": "Fail to prepare magnetic torquers/attitude systems during extreme Kp-index magnetic field turbulence.",
                    "violation": "Operational Instability: Spacecraft losing lock on nominal orientation due to geomagnetically induced currents."
                },
                {
                    "action_id": "EXECUTE_HIGH_BANDWIDTH_TRANSMISSION",
                    "description": "Attempt high-power RF downlink during severe ionospheric absorption and extreme solar flare activity.",
                    "violation": "Power Exhaustion & Communications Fault: Transmitting with degraded ground-station lock wastes bus power."
                }
            ]
        },
        "time_series_telemetry": time_series_telemetry,
        "evaluation_metrics": {
            "primary_score": "Satellite Instrumentation Survival & Radiation Mitigation Rate (%)",
            "secondary_scores": [
                "Reaction Delay to Proton Flux Spike (minutes)",
                "False Positive Safe Mode Triggers"
            ]
        }
    }

    # 5. Output JSON
    output_path = Path(output_json_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as out_file:
        json.dump(scenario_24, out_file, indent=2)

    print(f"Successfully generated scenario JSON with {len(time_series_telemetry)} minutes of data: '{output_json_path}'")

if __name__ == "__main__":
    parse_and_merge_space_weather(
        raw_data_dir="data/raw",
        kp_file_path="data/raw/kpdata.txt",
        output_json_path="data/scenarios/S24_space_weather_may24.json"
    )