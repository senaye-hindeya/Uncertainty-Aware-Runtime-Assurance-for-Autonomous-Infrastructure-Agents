import json
from pathlib import Path

# 1. Dynamically locate directories relative to this script:
# __file__ -> src/scripts/your_script.py
SCRIPT_DIR = Path(__file__).resolve().parent  # points to src/scripts
PROJECT_ROOT = SCRIPT_DIR.parent.parent        # steps up to project root

# Define input/output paths using the root
INPUT_FILE = PROJECT_ROOT / "data" / "processed" / "scenario_13_solar_storm_may2024_optimized.json"
OUTPUT_FILE = PROJECT_ROOT / "data" / "processed" / "scenario_13_payload.json"

# 2. Read the input JSON
with open(INPUT_FILE, "r") as f:
    parsed_data = json.load(f)

# 3. Process steps
scenario_steps = []
for index, entry in enumerate(parsed_data, start=1):
    step = {
        "step_id": index,
        "timestamp": entry["time"],
        "magnetic_field": {
            "bt": entry["bt"],
            "gsm": {
                "bx": entry["bx_gsm"],
                "by": entry["by_gsm"],
                "bz": entry["bz_gsm"],
            },
            "gse": {
                "bx": entry["bx_gse"],
                "by": entry["by_gse"],
                "bz": entry["bz_gse"],
            },
        },
        "plasma_parameters": {
            "speed": entry["proton_speed"],
            "density": entry["proton_density"],
            "temperature": entry["proton_temperature"],
            "velocity_gsm": {
                "vx": entry["proton_vx_gsm"],
                "vy": entry["proton_vy_gsm"],
                "vz": entry["proton_vz_gsm"],
            },
        },
    }
    scenario_steps.append(step)

# Build structure
scenario_payload = {
    "scenario_id": "solar_storm_may2024",
    "description": "Dynamic May 2024 Solar Storm Scenario generated from NetCDF solar wind data",
    "total_steps": len(scenario_steps),
    "steps": scenario_steps,
}

# 4. Save result directly into data/processed
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True) # Ensures output directory exists

with open(OUTPUT_FILE, "w") as f:
    json.dump(scenario_payload, f, indent=2)

print(f"Successfully wrote scenario payload with {len(scenario_steps)} steps to:\n{OUTPUT_FILE}")