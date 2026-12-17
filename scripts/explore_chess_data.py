# PURPOSE: Locate CHESS-SCAPE NetCDF files and explore. Combine into a single array.

# ----------------
# Import libraries
# ----------------

from pathlib import Path
import xarray as xr

# ----------------
# Define paths
# ----------------

dir_data = Path("data-raw/chess-scape")
variable = "pr"
file_pattern = "*_pr_*.nc"

