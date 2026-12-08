import os
import xarray as xr
# Dynamically resolve relative to this script's location
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
file_path = os.path.join(
    PROJECT_ROOT, "data", "raw", "sci_mpsh-l2", "sci_mpsh-l2-avg1m_g18_d20240510_v2-0-3.nc"
)
# Open the full NetCDF dataset
ds = xr.open_dataset(file_path, engine="netcdf4")
print("--- Dataset Overview ---")
print(ds)
ds.close()