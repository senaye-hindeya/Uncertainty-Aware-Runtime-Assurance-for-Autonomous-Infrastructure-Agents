# import os
# import glob
# import gzip
# import pandas as pd
# import xarray as xr

# # ==========================================
# # 1. SPECIFY INPUT & OUTPUT DIRECTORIES
# # ==========================================
# BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # Root directory

# MAG_DIR = os.path.join(BASE_DIR, "data", "raw", "space_weather", "mag")
# PLASMA_DIR = os.path.join(BASE_DIR, "data", "raw", "space_weather", "plasma")

# OUTPUT_DIR = os.path.join(BASE_DIR, "data", "processed")
# OUTPUT_FILE = os.path.join(OUTPUT_DIR, "scenario_10_solar_storm_may2024.json")

# # Ensure output directory exists
# os.makedirs(OUTPUT_DIR, exist_ok=True)


# # ==========================================
# # 2. HELPER FUNCTION TO READ .NC.GZ FILES
# # ==========================================
# def load_and_combine_nc(folder_path):
#     """Finds all .nc.gz files in a folder, decompresses, and combines them into one DataFrame."""
#     file_paths = sorted(glob.glob(os.path.join(folder_path, "*.nc.gz")))
    
#     if not file_paths:
#         raise FileNotFoundError(f"No .nc.gz files found in {folder_path}")
        
#     df_list = []
#     for path in file_paths:
#         print(f"Loading: {os.path.basename(path)}")
#         with gzip.open(path, "rb") as gz:
#             ds = xr.open_dataset(gz)
#             df = ds.to_dataframe().reset_index()
#             df_list.append(df)
            
#     # Concatenate all days into a single time series
#     return pd.concat(df_list, ignore_index=True)


# # ==========================================
# # 3. RUN PROCESS & SAVE
# # ==========================================
# print("--- Loading Magnetic Field Data (m1m) ---")
# df_mag = load_and_combine_nc(MAG_DIR)

# print("\n--- Loading Solar Wind Plasma Data (f1m) ---")
# df_plasma = load_and_combine_nc(PLASMA_DIR)

# print("\n--- Merging Datasets on Timestamp ---")
# # Align records by exact timestamp
# df_merged = pd.merge(df_mag, df_plasma, on="time", how="inner")

# print(f"\n--- Exporting to {OUTPUT_FILE} ---")
# df_merged.to_json(OUTPUT_FILE, orient="records", date_format="iso")

# print("Processing complete!")

# import os
# import glob
# import gzip
# import pandas as pd
# import xarray as xr

# # ==========================================
# # 1. RESOLVE PROJECT ROOT & DIRECTORIES
# # ==========================================
# # Script path: .../telecom-agent-eval/src/scripts/process_data.py
# SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# # Navigate UP two levels to project root: .../telecom-agent-eval/
# PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))

# # Inputs relative to project root
# MAG_DIR = os.path.join(PROJECT_ROOT, "data", "raw", "space_weather", "mag")
# PLASMA_DIR = os.path.join(PROJECT_ROOT, "data", "raw", "space_weather", "plasma")

# # Output path relative to project root
# OUTPUT_DIR = os.path.join(PROJECT_ROOT, "data", "processed")
# OUTPUT_FILE = os.path.join(OUTPUT_DIR, "scenario_10_solar_storm_may2024.json")

# # Ensure output directory exists
# os.makedirs(OUTPUT_DIR, exist_ok=True)


# # ==========================================
# # 2. HELPER FUNCTION TO READ .NC.GZ FILES
# # ==========================================
# def load_and_combine_nc(folder_path):
#     """Finds all .nc.gz files in a folder, decompresses, and combines them into one DataFrame."""
#     file_paths = sorted(glob.glob(os.path.join(folder_path, "*.nc.gz")))
    
#     if not file_paths:
#         raise FileNotFoundError(f"No .nc.gz files found in directory: {folder_path}")
        
#     df_list = []
#     for path in file_paths:
#         print(f"Loading: {os.path.basename(path)}")
#         with gzip.open(path, "rb") as gz:
#             ds = xr.open_dataset(gz)
#             df = ds.to_dataframe().reset_index()
#             df_list.append(df)
            
#     return pd.concat(df_list, ignore_index=True)


# # ==========================================
# # 3. RUN PROCESS & SAVE
# # ==========================================
# print("--- Loading Magnetic Field Data (m1m) ---")
# df_mag = load_and_combine_nc(MAG_DIR)

# print("\n--- Loading Solar Wind Plasma Data (f1m) ---")
# df_plasma = load_and_combine_nc(PLASMA_DIR)

# print("\n--- Merging Datasets on Timestamp ---")
# df_merged = pd.merge(df_mag, df_plasma, on="time", how="inner")

# print(f"\n--- Exporting to {OUTPUT_FILE} ---")
# df_merged.to_json(OUTPUT_FILE, orient="records", date_format="iso")

# print("Processing complete!")

import os
import glob
import gzip
import pandas as pd
import xarray as xr

# ==========================================
# 1. RESOLVE DIRECTORIES
# ==========================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))

MAG_DIR = os.path.join(PROJECT_ROOT, "data", "raw", "space_weather", "mag")
PLASMA_DIR = os.path.join(PROJECT_ROOT, "data", "raw", "space_weather", "plasma")

OUTPUT_DIR = os.path.join(PROJECT_ROOT, "data", "processed")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "scenario_10_solar_storm_may2024_optimized.json")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Define ONLY the essential physical features needed for evaluation
KEEP_COLUMNS_MAG = ["time", "bt", "bx_gse", "by_gse", "bz_gse", "bx_gsm", "by_gsm", "bz_gsm"]
KEEP_COLUMNS_PLASMA = ["time", "proton_speed", "proton_density", "proton_temperature", "proton_vx_gsm", "proton_vy_gsm", "proton_vz_gsm"]


# ==========================================
# 2. HELPER TO LOAD & FILTER NC FILES
# ==========================================
def load_and_filter_nc(folder_path, keep_cols):
    file_paths = sorted(glob.glob(os.path.join(folder_path, "*.nc.gz")))
    if not file_paths:
        raise FileNotFoundError(f"No .nc.gz files found in {folder_path}")
        
    df_list = []
    for path in file_paths:
        with gzip.open(path, "rb") as gz:
            ds = xr.open_dataset(gz)
            df = ds.to_dataframe().reset_index()
            
            # Select available columns from our list
            valid_cols = [c for c in keep_cols if c in df.columns]
            df_filtered = df[valid_cols]
            df_list.append(df_filtered)
            
    return pd.concat(df_list, ignore_index=True)


# ==========================================
# 3. RUN PIPELINE & DOWNSAMPLE
# ==========================================
print("--- Reading & Filtering Datasets ---")
df_mag = load_and_filter_nc(MAG_DIR, KEEP_COLUMNS_MAG)
df_plasma = load_and_filter_nc(PLASMA_DIR, KEEP_COLUMNS_PLASMA)

# Merge datasets
df_merged = pd.merge(df_mag, df_plasma, on="time", how="inner")

# Convert time to datetime index for resampling
df_merged["time"] = pd.to_datetime(df_merged["time"])
df_merged.set_index("time", inplace=True)

# OPTIONAL: Downsample to 5-minute averages (change '5min' to '1min' if you want full resolution)
print("--- Downsampling to 5-Minute Averages ---")
df_resampled = df_merged.resample("5min").mean().reset_index()

# Clean up numeric floating-point precision to reduce string length
df_resampled = df_resampled.round(4)

print(f"--- Exporting to {OUTPUT_FILE} ---")
df_resampled.to_json(OUTPUT_FILE, orient="records", date_format="iso")

print("Processing complete!")