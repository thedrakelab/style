# Figure gallery

Templates for common kinds of figures, each in Python ([`python/`](python/)) and Julia
([`julia/`](julia/)), in the lab style. Copy the one closest to what you need and swap in your
own data.

Every script has the same shape:

1. **Header**: what the figure shows, and an example of loading your own data in its place.
2. **Data**: the arrays the figure needs. Replace this section with your own loading code.
   The globe examples read real model output: GFDL-ESM4 on a regular grid and E3SM on its
   unstructured meshes (see [Model data](#model-data)). The others use `synthetic_data`
   ([`.py`](python/synthetic_data.py), [`.jl`](julia/synthetic_data.jl)), so they run without
   downloading anything.
3. **Figure**: the plotting, which stays the same with real data.

Each figure comes in two versions: one for data on a **structured grid** (a regular lon-lat or
x-y grid), and one for data on an **unstructured mesh** like MPAS-Ocean's (unstructured in the
horizontal, structured in the vertical). The unstructured version is the same figure, with the
same fields and camera, so you can compare the two scripts line by line.

| | Python | Julia |
|---|---|---|
| 2D figures | matplotlib, Cartopy | CairoMakie, GeoMakie |
| 3D figures | [PyVista](https://docs.pyvista.org) (VTK, the engine behind ParaView) | [GLMakie](https://docs.makie.org) (OpenGL) |

## Line plot of 1D data

[`line.py`](python/line.py) · [`line.jl`](julia/line.jl)

| Python | Julia |
|---|---|
| ![](images/python/line.png) | ![](images/julia/line.png) |

## Heatmap of 2D data: a latitude-depth section

On an unstructured mesh, the section runs down a meridian and takes each column from the cell the
meridian passes through, so the columns have the uneven widths of the cells it crosses.

| | Python | Julia |
|---|---|---|
| Structured grid<br>[`.py`](python/heatmap.py) · [`.jl`](julia/heatmap.jl) | ![](images/python/heatmap.png) | ![](images/julia/heatmap.png) |
| Unstructured mesh<br>[`.py`](python/heatmap_unstructured.py) · [`.jl`](julia/heatmap_unstructured.jl) | ![](images/python/heatmap_unstructured.png) | ![](images/julia/heatmap_unstructured.png) |

## A field on the globe, from a chosen camera position

Sea surface temperature from GFDL-ESM4 (1° grid) and from E3SM's oQU240 MPAS-Ocean mesh.
An orthographic projection is the view of a sphere from far away, so the camera is set by the
longitude and latitude it looks down on (`CAMERA_LON`, `CAMERA_LAT`). On an unstructured mesh, each
cell is drawn as a polygon of its corners, and only cells on the near side are drawn.

| | Python | Julia |
|---|---|---|
| Structured grid<br>[`.py`](python/globe_map.py) · [`.jl`](julia/globe_map.jl) | ![](images/python/globe_map.png) | ![](images/julia/globe_map.png) |
| Unstructured mesh<br>[`.py`](python/globe_map_unstructured.py) · [`.jl`](julia/globe_map_unstructured.jl) | ![](images/python/globe_map_unstructured.png) | ![](images/julia/globe_map_unstructured.png) |

The Python versions fetch Natural Earth coastlines the first time they run.

## 3D surfaces in Cartesian space: bathymetry and tracer isosurfaces

Modeled on the lab's Brazil Basin tracer-release animation: a tracer blob spreads over rough
ridge-flank topography and up a canyon. The isosurfaces are log-spaced and translucent, and the
vertical is exaggerated 10×. `CAMERA` sets the eye position, the point it looks at, and the up
direction. In PyVista you can copy these from `plotter.camera_position` after framing the view in
an interactive window.

On an unstructured mesh, the seafloor is the surface through the cell centers (triangles
outlined), and each triangle stacked over two levels is a wedge. PyVista contours the tracer on
the wedges directly; the Julia version splits each wedge into three tetrahedra and contours those.

| | Python | Julia |
|---|---|---|
| Structured grid<br>[`.py`](python/tracer_3d.py) · [`.jl`](julia/tracer_3d.jl) | ![](images/python/tracer_3d.png) | ![](images/julia/tracer_3d.png) |
| Unstructured mesh<br>[`.py`](python/tracer_3d_unstructured.py) · [`.jl`](julia/tracer_3d_unstructured.jl) | ![](images/python/tracer_3d_unstructured.png) | ![](images/julia/tracer_3d_unstructured.png) |

## 3D surface on the sphere: relief with vertical exaggeration

Seafloor and land heights from GFDL-ESM4 (1° grid) and from E3SM (its unstructured ne30pg2
atmosphere grid, with ocean depths from its oQU240 ocean mesh). Ocean depths and ice-sheet heights
are a few kilometers on a 6371-km sphere, so the radius is `R + VERTICAL_EXAGGERATION * elevation`.
The camera is set by the longitude and latitude it looks down on and by its distance from Earth's
center.

| | Python | Julia |
|---|---|---|
| Structured grid<br>[`.py`](python/globe_relief_3d.py) · [`.jl`](julia/globe_relief_3d.jl) | ![](images/python/globe_relief_3d.png) | ![](images/julia/globe_relief_3d.png) |
| Unstructured mesh<br>[`.py`](python/globe_relief_3d_unstructured.py) · [`.jl`](julia/globe_relief_3d_unstructured.jl) | ![](images/python/globe_relief_3d_unstructured.png) | ![](images/julia/globe_relief_3d_unstructured.png) |

## Model data

The globe examples plot low-resolution output from two Earth system models. Download it once with
the scripts in [`data/`](data/), which write small netCDF files there (git ignores them):

```bash
pip install xarray zarr fsspec aiohttp requests netCDF4 scipy
python data/download_gfdl_esm4.py   # GFDL-ESM4, from the public CMIP6 archive on Google Cloud (~1 MB)
python data/download_e3sm.py        # E3SM input files, from E3SM's public data server (~40 MB)
```

- **GFDL-ESM4** (historical run, regridded to 1° x 1°): sea surface temperature (2014 mean), ocean
  depth and land surface height.
- **E3SM**: the oQU240 MPAS-Ocean mesh (7,153 cells, ~240 km apart) with its bathymetry and initial
  sea surface temperature, and the land surface height on the ne30pg2 atmosphere grid (21,600
  columns, ~1°). The script also triangulates the atmosphere columns, which don't come with a mesh.

The plotting scripts only read these files, so to plot your own model output, change the file
name and variable names in a script's Data section.

## About the unstructured meshes

The synthetic meshes come from `synthetic_data`:

- `mpas_mesh(level)` is a quasi-uniform spherical Voronoi mesh (hexagons plus 12 pentagons), like
  MPAS-Ocean's. It is returned under the variable names of an MPAS mesh file (`lonCell`,
  `latCell`, `verticesOnCell`, `cellsOnVertex`, …), so with real output you read those variables
  from the file instead. In Python, subtract 1 from the connectivity arrays, since MPAS counts
  from 1.
- `planar_mesh(width, height, spacing)` gives the cell centers of an irregular planar mesh and the
  triangles joining neighbors, as in a regional or idealized (x-y) run.

The recurring trick: values live at cell centers, and the triangles joining neighboring centers
(`cellsOnVertex`) turn them into a surface, a contour, or, stacked over levels, a volume.

## Running the scripts

```bash
# Python (from examples/gallery/python; the globe examples need the model data, see above)
pip install "ocdstyle @ git+https://github.com/thedrakelab/style" cartopy pyvista xarray netCDF4
python line.py                 # writes examples/gallery/images/python/line.png

# Julia (from examples/gallery/julia)
julia --project=. -e 'using Pkg; Pkg.instantiate()'
julia --project=. line.jl      # writes examples/gallery/images/julia/line.png
```

When you copy a script into your own project, copy `synthetic_data` with it, or delete the
`synthetic_data` import once you load your own data.

The 3D scripts render off screen. On a laptop they use the GPU. On a headless Linux machine
(a cluster or CI), PyVista needs OSMesa or EGL (`apt install libosmesa6`), and GLMakie needs a
virtual display (`xvfb-run julia --project=. tracer_3d.jl`).
