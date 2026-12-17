# PURPOSE: Locate CHESS-SCAPE NetCDF files and explore. Combine into a single array.

# ----------------
# import libraries
# ----------------

from pathlib import Path
import xarray as xr

# ------------
# define paths
# ------------

dir_data = Path("data-raw/chess-scape")
variable = "pr"
file_pattern = "*_pr_*.nc"

# -----------------------------------
# find and group the downloaded files
# -----------------------------------

def find_files():
    """All matching files, assuming the layout rcp/member/annual/file.nc"""
    files = sorted(dir_data.glob(f"rcp*/*/annual/{file_pattern}"))
    print(f"Found {len(files)} files matching {file_pattern} in {dir_data}")
    if not files:
        raise FileNotFoundError(f"No files found matching {file_pattern} in {dir_data}")
    "Check dir_data, folder layout and file_pattern"
    return files

files = find_files()
print(files)

