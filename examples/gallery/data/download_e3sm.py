"""Download low-resolution E3SM fields for the unstructured-mesh globe examples.

E3SM is the US Department of Energy's Earth system model. Its ocean, MPAS-Ocean, runs on an
unstructured mesh of mostly hexagonal cells. This script downloads two small input files of E3SM's
from its public data server (https://web.lcrc.anl.gov/public/e3sm/inputdata/) and writes the
pieces the examples need as netCDF files next to it:

    e3sm_oQU240_ocean.nc  The oQU240 MPAS-Ocean mesh (7,153 cells, ~240 km apart; ocean cells only)
                          with its mesh variables (lonCell, latCell, lonVertex, latVertex,
                          nEdgesOnCell, verticesOnCell, cellsOnVertex; radians and 1-based indices,
                          as in any MPAS file), bottomDepth [m], and sst [°C], the top layer of the
                          initial temperature (from observed climatology)
    e3sm_ne30pg2_relief.nc  Surface height [m] at the 21,600 columns of E3SM's ~1° atmosphere grid
                          (ne30pg2, also unstructured): the land and ice-sheet surface from the
                          atmosphere's topography file over land, and minus the depth of the
                          nearest oQU240 cell over the ocean. Also `triangles`, the triangles joining
                          neighboring columns (1-based), found as the convex hull of the column
                          centers on the unit sphere (a Delaunay triangulation on the sphere).

    pip install xarray netCDF4 scipy
    python download_e3sm.py         # ~40 MB downloaded, ~2 MB written
"""
import shutil
import urllib.request
from pathlib import Path

import numpy as np
import xarray as xr
from scipy.spatial import ConvexHull, cKDTree

HERE = Path(__file__).resolve().parent
SERVER = "https://web.lcrc.anl.gov/public/e3sm/inputdata/"
OCEAN = SERVER + "ocn/mpas-o/oQU240/ocean.QU.240km.20261118.nc"
TOPO = SERVER + "atm/cam/topo/USGS-gtopo30_ne30np4pg2_x6t-SGH.c20210614.nc"
G = 9.80616  # m s-2, E3SM's gravity


def download(url):
    path = HERE / "downloads" / url.rsplit("/", 1)[1]
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        print(f"downloading {url}")
        # The server turns away Python's default user agent (HTTP 403), so name the script instead
        request = urllib.request.Request(url, headers={"User-Agent": "download_e3sm.py (curl-compatible)"})
        with urllib.request.urlopen(request) as response, open(path, "wb") as f:
            shutil.copyfileobj(response, f)
    return path


def NO_FILL(ds):  # plain floats and integers, without fill values
    return {v: {"_FillValue": None} for v in ds.variables}


def unit(lon, lat):  # radians
    return np.column_stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])


# --- MPAS-Ocean mesh, bathymetry and SST ----------------------------------------------------------------
mpas = xr.open_dataset(download(OCEAN), decode_times=False).isel(Time=0)
mesh_vars = ["lonCell", "latCell", "lonVertex", "latVertex", "nEdgesOnCell", "verticesOnCell", "cellsOnVertex"]
ocean = mpas[mesh_vars + ["bottomDepth"]]
ocean["sst"] = mpas.temperature.isel(nVertLevels=0)
ocean.bottomDepth.attrs = {"long_name": "depth of the seafloor", "units": "m"}
ocean.sst.attrs = {"long_name": "sea surface temperature (top layer of the initial state)", "units": "degC"}
for v in ("lonCell", "latCell", "lonVertex", "latVertex"):
    ocean[v].attrs = {"units": "radians"}
ocean.attrs = {"source": OCEAN}
ocean.to_netcdf(HERE / "e3sm_oQU240_ocean.nc", encoding=NO_FILL(ocean))

# --- Relief on the ne30pg2 atmosphere columns -------------------------------------------------------------
topo = xr.open_dataset(download(TOPO))
lon, lat = topo.lon.values, topo.lat.values  # degrees
points = unit(np.deg2rad(lon), np.deg2rad(lat))
nearest = cKDTree(unit(ocean.lonCell.values, ocean.latCell.values)).query(points)[1]
land = topo.LANDFRAC.values >= 0.5
elevation = np.where(land, topo.PHIS.values / G, -ocean.bottomDepth.values[nearest])

triangles = ConvexHull(points).simplices  # every triangle of the hull joins three neighboring columns
outward = np.einsum("ij,ij->i", np.cross(points[triangles[:, 1]] - points[triangles[:, 0]],
                                          points[triangles[:, 2]] - points[triangles[:, 0]]), points[triangles[:, 0]]) > 0
triangles[~outward] = triangles[~outward][:, ::-1]  # counterclockwise seen from outside

relief = xr.Dataset(
    {"elevation": ("ncol", elevation, {"long_name": "height of the surface (land, ice) or seafloor", "units": "m"}),
     "triangles": (("nTriangles", "three"), triangles.astype("int32") + 1,
                   {"long_name": "the three columns at each triangle's corners (1-based)"})},
    coords={"lon": ("ncol", lon, {"units": "degrees_east"}), "lat": ("ncol", lat, {"units": "degrees_north"})},
    attrs={"source": f"land: {TOPO}; ocean: bottomDepth of the nearest cell of {OCEAN}"})
relief.to_netcdf(HERE / "e3sm_ne30pg2_relief.nc", encoding=NO_FILL(relief))

for f in ("e3sm_oQU240_ocean.nc", "e3sm_ne30pg2_relief.nc"):
    print(f"wrote {HERE / f} ({(HERE / f).stat().st_size / 1e6:.1f} MB)")
