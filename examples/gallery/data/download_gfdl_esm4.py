"""Download low-resolution GFDL-ESM4 fields for the structured-grid globe examples.

GFDL-ESM4 is GFDL's Earth system model for CMIP6. Its output is mirrored, as Zarr stores that
anyone can read without an account, in Google Cloud's CMIP6 archive (https://pangeo-data.github.io/
pangeo-cmip6-cloud/). This script reads only the pieces the examples need and writes them as
small netCDF files next to it, on GFDL's 1° x 1° regridded ocean grid ("gr"):

    gfdl_esm4_sst.nc      tos: sea surface temperature [°C], the 2014 annual mean of the
                          historical run (r1i1p1f1)
    gfdl_esm4_relief.nc   deptho: ocean depth [m] (the sum of the ocean cell thicknesses, thkcello),
                          orog: surface height of land and ice sheets [m] (interpolated from the
                          1.25° x 1° atmosphere grid)

    pip install xarray zarr fsspec aiohttp requests netCDF4 scipy
    python download_gfdl_esm4.py         # ~10 MB read, ~1 MB written
"""
from pathlib import Path

import xarray as xr

HERE = Path(__file__).resolve().parent
STORE = "https://storage.googleapis.com/cmip6/CMIP6/CMIP/NOAA-GFDL/GFDL-ESM4/historical/r1i1p1f1/"


def NO_FILL(ds):  # keep NaN as NaN, so every reader gets plain floats
    return {v: {"_FillValue": None} for v in ds.variables}


def open_zarr(path):
    return xr.open_zarr(STORE + path, consolidated=True)


# Sea surface temperature: one year of monthly means, averaged
tos = open_zarr("Omon/tos/gr/v20190726/").tos.sel(time="2014").mean("time", keep_attrs=True)
sst = xr.Dataset({"tos": tos.drop_vars(["lat_bnds", "lon_bnds"], errors="ignore")})
sst.attrs = {"source": "GFDL-ESM4 historical r1i1p1f1, Omon tos (gr), annual mean of 2014",
             "url": STORE + "Omon/tos/gr/v20190726/"}
sst.to_netcdf(HERE / "gfdl_esm4_sst.nc", encoding=NO_FILL(sst))

# Relief: ocean depth from the cell thicknesses, and land height on the same grid
thkcello = open_zarr("Ofx/thkcello/gr/v20190726/").thkcello
deptho = thkcello.sum("lev").rename("deptho")  # land columns sum to 0
deptho.attrs = {"long_name": "Sea floor depth below geoid", "units": "m"}
orog = open_zarr("fx/orog/gr1/v20190726/").orog
orog = xr.concat([orog.isel(lon=[-1]).assign_coords(lon=orog.lon[-1:] - 360), orog,
                  orog.isel(lon=[0]).assign_coords(lon=orog.lon[:1] + 360)], "lon")  # wrap around in longitude
orog = orog.interp(lat=deptho.lat, lon=deptho.lon)  # from 1.25° x 1° to 1° x 1°
relief = xr.Dataset({"deptho": deptho, "orog": orog}).drop_vars(
    ["lat_bnds", "lon_bnds", "lev_bnds", "height"], errors="ignore")
relief.attrs = {"source": "GFDL-ESM4 historical r1i1p1f1: Ofx thkcello (gr), fx orog (gr1)",
                "url": STORE}
relief.to_netcdf(HERE / "gfdl_esm4_relief.nc", encoding=NO_FILL(relief))

for f in ("gfdl_esm4_sst.nc", "gfdl_esm4_relief.nc"):
    print(f"wrote {HERE / f} ({(HERE / f).stat().st_size / 1e6:.1f} MB)")
