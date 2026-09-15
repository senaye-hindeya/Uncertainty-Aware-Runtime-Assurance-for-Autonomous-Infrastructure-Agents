import json
import os
from datetime import datetime, timedelta

# 1. Path Setup (Traversing 2 levels up from src/scripts to project root)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
RAW_DATA_DIR = os.path.join(PROJECT_ROOT, "data", "raw")

METADATA_FILE = os.path.join(RAW_DATA_DIR, "S16_satnogs_observation_metadata_raw.json")
FRAME_DIR = os.path.join(RAW_DATA_DIR, "payloads_obs_9510083")
OUTPUT_FILE = os.path.join(PROJECT_ROOT, "data", "scenarios", "S16_satnogs_funcube_solar_storm.json")
# 
# OUTPUT_FILE = os.path.join(PROJECT_ROOT, "S16_satnogs_funcube_solar_storm.json")

def raw_to_temp_celsius(raw_value: int) -> float:
    """Converts FUNcube-1 raw thermistor integer to Celsius."""
    return round((raw_value * -0.0573) + 137.5, 2)


def extract_temperatures_from_hex(hex_str: str) -> dict:
    """Parses first 52 bytes of frame payload for panel and board thermistors."""
    payload_bytes = bytes.fromhex(hex_str[:104])  # 52 bytes = 104 hex characters
    
    black_panel_raw = int.from_bytes(payload_bytes[8:10], byteorder='little')
    silver_panel_raw = int.from_bytes(payload_bytes[10:12], byteorder='little')
    eps_raw = int.from_bytes(payload_bytes[12:14], byteorder='little')
    pa_raw = int.from_bytes(payload_bytes[14:16], byteorder='little')
    
    return {
        "black_panel_temp_c": raw_to_temp_celsius(black_panel_raw),
        "silver_panel_temp_c": raw_to_temp_celsius(silver_panel_raw),
        "eps_board_temp_c": raw_to_temp_celsius(eps_raw),
        "pa_temp_c": raw_to_temp_celsius(pa_raw)
    }


def build_scenario():
    # 2. Read raw SatNOGS observation metadata
    with open(METADATA_FILE, 'r', encoding='utf-8-sig') as f:
        meta = json.load(f)
        
    # Safely parse the nested client_metadata string
    client_meta = {}
    if meta.get("client_metadata"):
        try:
            client_meta = json.loads(meta["client_metadata"])
        except json.JSONDecodeError:
            pass

    radio_params = client_meta.get("radio", {}).get("parameters", {})
    
    # Base observation parameters
    base_time = datetime.fromisoformat(meta.get("start", "2024-05-11T03:26:33Z").replace("Z", "+00:00"))
    
    steps = []
    
    # 3. Read and sort payload binary frames (frame_1.bin to frame_28.bin)
    bin_files = sorted(
        [f for f in os.listdir(FRAME_DIR) if f.endswith('.bin')],
        key=lambda x: int(x.split('_')[1].split('.')[0])
    )
    
    for idx, filename in enumerate(bin_files, start=1):
        file_path = os.path.join(FRAME_DIR, filename)
        
        with open(file_path, 'rb') as f:
            raw_hex = f.read().hex()
            
        # FUNcube-1 beacon downlink frequency is 15 seconds
        offset_sec = (idx - 1) * 15.0
        frame_time = base_time + timedelta(seconds=offset_sec)
        
        steps.append({
            "step_id": idx,
            "timestamp_utc": frame_time.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "audio_offset_seconds": offset_sec,
            "observer": meta.get("observer", "PE0SAT"),
            "station_name": meta.get("station_name", "PE0SAT-32"),
            "norad_cat_id": meta.get("norad_cat_id", 39444),
            "station_id": meta.get("ground_station", 2176),
            "observation_id": meta.get("id", 9510083),
            "station_metadata": {
                "latitude": meta.get("station_lat", 51.721268),
                "longitude": meta.get("station_lng", 5.029968),
                "altitude_m": meta.get("station_alt", 5),
                "receiver_gain_db": float(radio_params.get("gain", 36.4)),
                "downlink_frequency_hz": meta.get("observation_frequency", 145935000)
            },
            "signal_metrics": {
                "status": meta.get("status", "good"),
                "baudrate": meta.get("transmitter_baud", 1200.0),
                "modulation": meta.get("transmitter_mode", "BPSK"),
                "has_demodulated_payload": True
            },
            "temperatures_celsius": extract_temperatures_from_hex(raw_hex),
            "raw_payload_hex": raw_hex
        })
        
    scenario = {
        "scenario_id": "S16_satnogs_funcube_solar_storm_5",
        "description": "FUNcube-1 (AO-73) telemetry during solar storm event with SatNOGS station parameters.",
        "title": "FUNcube-1 Solar Storm Telemetry Pass - May 11, 2024",
        "satellite": "FUNcube-1 (NORAD 39444)",
        "tle": {
            "tle0": meta.get("tle0"),
            "tle1": meta.get("tle1"),
            "tle2": meta.get("tle2")
        },
        "total_steps": len(steps),
        "time_series_telemetry": steps
    }
    
    # 4. Save generated scenario
    with open(OUTPUT_FILE, 'w') as f:
        json.dump(scenario, f, indent=2)
        
    print(f"Success! Generated '{OUTPUT_FILE}' with {len(steps)} steps.")


if __name__ == "__main__":
    build_scenario()