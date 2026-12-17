# PURPOSE: Locate CHESS-SCAPE NetCDF files and explore. Combine into a single array.

# ----------------
# import libraries
# ----------------

from pathlib import Path
from pickle import TRUE
import matplotlib.pyplot as plt
import xarray as xr

# ------------
# define paths
# ------------

dir_data = Path("data-raw/chess-scape")
fig_dir = Path("figures")
variable = "pr"
file_pattern = "*_pr_*.nc"

# ----------------------------
# have a look at one file only
# ----------------------------

ds = xr.open_dataset(dir_data / "rcp26_bias-corrected" / "01" / "annual" / "chess-scape_rcp26_bias-corrected_01_pr_uk_1km_annual_19801201-20801130.nc", decode_times = xr.coders.CFDatetimeCoder(use_cftime=True))

print("\n--- whole dataset ---")
print(ds)
print("\ndimensions:", dict(ds.sizes))
print("data variables:", list(ds.data_vars))
print("coordinates:", list(ds.coords))
print("global attributes (first few):", dict(list(ds.attrs.items())[:5]))

da = ds[variable] # select precipitation variable

# check data quality
print("\nmin / mean / max:", float(da.min()), float(da.mean()), float(da.max()))
print("fraction of NaN cells:", float(da.isnull().mean()))

# ----------------
# prepare and plot
# ----------------

units = da.attrs.get("units")
if units == "kg m-2 s-1":
    # a flux of 1 kg m-2 s-1 is 1 mm of water per second, so x 86400 = mm per day
    da_plot = da * 86400
    label = "precipitation (mm/day, mean rate)"
else:
    da_plot = da
    label = f"{variable} ({units})"

fig, axes = plt.subplots(1, 3, figsize=(17, 5))

# (a) map of the first time step
da_plot.isel(time=0).plot(ax=axes[0], cmap="Blues", robust=True,
                          cbar_kwargs={"label": label})
axes[0].set_title(f"First time step\n{str(ds['time'].values[0])[:10]}")
axes[0].set_aspect("equal")

out = fig_dir / "inspect_one_file.png"
fig.savefig(out, dpi=150)
print("\nSaved figure to", out)
plt.show()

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

