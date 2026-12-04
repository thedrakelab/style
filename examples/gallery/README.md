# Figure gallery

Common kinds of figures, each made two ways: with pure-Python code
([`python/`](python/)) and with pure-Julia code ([`julia/`](julia/)). The scripts use the
lab style (`ocdstyle` and `OCDStyle`) and synthetic data, so each one runs on its own without
downloading anything. The only exception is the Python globe map, which fetches Natural Earth
coastlines the first time it runs.

| | Python | Julia |
|---|---|---|
| 2D figures | matplotlib, Cartopy | CairoMakie, GeoMakie |
| 3D figures | [PyVista](https://docs.pyvista.org) (VTK, the engine behind ParaView) | [GLMakie](https://docs.makie.org) (OpenGL) |

## 1. Line plot of 1D data

[`python/01_line.py`](python/01_line.py) · [`julia/01_line.jl`](julia/01_line.jl)

| Python | Julia |
|---|---|
| ![](images/python_01_line.png) | ![](images/julia_01_line.png) |

## 2. Heatmap of 2D data

[`python/02_heatmap.py`](python/02_heatmap.py) · [`julia/02_heatmap.jl`](julia/02_heatmap.jl)

| Python | Julia |
|---|---|
| ![](images/python_02_heatmap.png) | ![](images/julia_02_heatmap.png) |

## 3. Lat/lon field on the globe, from a chosen camera position

An orthographic projection is the view of a sphere from far away, so the camera is set by the
longitude and latitude it looks down on (`CAMERA_LON`, `CAMERA_LAT`).

[`python/03_globe_map.py`](python/03_globe_map.py) · [`julia/03_globe_map.jl`](julia/03_globe_map.jl)

| Python | Julia |
|---|---|
| ![](images/python_03_globe_map.png) | ![](images/julia_03_globe_map.png) |

## 4. 3D surfaces in Cartesian space: bathymetry and tracer isosurfaces

Modeled on the lab's Brazil Basin tracer-release animation: a tracer blob spreads over rough
ridge-flank topography and up a canyon. The isosurfaces are log-spaced and translucent, and the
vertical axis is exaggerated 10×. `CAMERA` sets the eye position, the point it looks at, and the
up direction. In PyVista you can copy these from `plotter.camera_position` after framing the view
in an interactive window.

[`python/04_tracer_3d.py`](python/04_tracer_3d.py) · [`julia/04_tracer_3d.jl`](julia/04_tracer_3d.jl)

| Python | Julia |
|---|---|
| ![](images/python_04_tracer_3d.png) | ![](images/julia_04_tracer_3d.png) |

## 5. 3D surface in spherical coordinates: relief with vertical exaggeration

Ocean depths and ice-sheet heights are a few kilometers on a 6371-km sphere, so the radius is
`R + VERTICAL_EXAGGERATION * elevation`. The camera is set by the longitude and latitude it looks
down on and by its distance from Earth's center.

[`python/05_globe_relief_3d.py`](python/05_globe_relief_3d.py) · [`julia/05_globe_relief_3d.jl`](julia/05_globe_relief_3d.jl)

| Python | Julia |
|---|---|
| ![](images/python_05_globe_relief_3d.png) | ![](images/julia_05_globe_relief_3d.png) |

## Unstructured data (MPAS-like meshes)

Examples 6–9 are examples 2–5 again, with the same fields, figures and cameras, but with the data on
an unstructured horizontal mesh like MPAS-Ocean's (structured in the vertical). The meshes are
synthetic and come from [`python/mpas_like_mesh.py`](python/mpas_like_mesh.py) and
[`julia/mpas_like_mesh.jl`](julia/mpas_like_mesh.jl):

- `mpas_like_mesh(level)` is a quasi-uniform spherical Voronoi mesh (hexagons plus 12 pentagons). It
  is returned under the variable names of an MPAS mesh file (`lonCell`, `latCell`, `verticesOnCell`,
  `cellsOnVertex`, …), so to use real output, read those variables from the file instead. In Python,
  subtract 1 from the connectivity arrays, since MPAS counts from 1.
- `planar_mesh(width, height, spacing)` gives the cell centers of an irregular planar mesh and the
  triangles joining neighbors, as in a regional or idealized (x-y) run.

The recurring trick: values live at cell centers, and the triangles joining neighboring centers
(`cellsOnVertex`) turn them into a surface, a contour, or, stacked over layers, a volume.

### 6. Heatmap of 2D data (example 2)

The section takes each column from the cell the meridian passes through, so the columns have the
uneven widths of the cells it crosses. The vertical is structured, so the plotting is as in example 2.

[`python/06_unstructured_heatmap.py`](python/06_unstructured_heatmap.py) · [`julia/06_unstructured_heatmap.jl`](julia/06_unstructured_heatmap.jl)

| Python | Julia |
|---|---|
| ![](images/python_06_unstructured_heatmap.png) | ![](images/julia_06_unstructured_heatmap.png) |

### 7. Field on the globe from a chosen camera position (example 3)

Each cell is drawn as a polygon of its corners. Only cells on the near side are drawn, with
corners past the horizon moved onto it.

[`python/07_unstructured_globe_map.py`](python/07_unstructured_globe_map.py) · [`julia/07_unstructured_globe_map.jl`](julia/07_unstructured_globe_map.jl)

| Python | Julia |
|---|---|
| ![](images/python_07_unstructured_globe_map.png) | ![](images/julia_07_unstructured_globe_map.png) |

### 8. 3D bathymetry and tracer isosurfaces (example 4)

The seafloor is the triangulated surface through the cell centers (triangles outlined). Each
triangle stacked over two layers is a wedge. PyVista contours the tracer on an unstructured grid of
wedges; the Julia version splits each wedge into three tetrahedra and contours those (marching
tetrahedra, the unstructured counterpart of marching cubes).

[`python/08_unstructured_tracer_3d.py`](python/08_unstructured_tracer_3d.py) · [`julia/08_unstructured_tracer_3d.jl`](julia/08_unstructured_tracer_3d.jl)

| Python | Julia |
|---|---|
| ![](images/python_08_unstructured_tracer_3d.png) | ![](images/julia_08_unstructured_tracer_3d.png) |

### 9. 3D relief on the sphere with vertical exaggeration (example 5)

The triangulated surface through the cell centers, each raised by its exaggerated elevation.

[`python/09_unstructured_globe_relief_3d.py`](python/09_unstructured_globe_relief_3d.py) · [`julia/09_unstructured_globe_relief_3d.jl`](julia/09_unstructured_globe_relief_3d.jl)

| Python | Julia |
|---|---|
| ![](images/python_09_unstructured_globe_relief_3d.png) | ![](images/julia_09_unstructured_globe_relief_3d.png) |

## Running the scripts

```bash
# Python
pip install "ocdstyle @ git+https://github.com/thedrakelab/style" cartopy pyvista
python examples/gallery/python/01_line.py      # writes examples/gallery/images/python_01_line.png

# Julia (from examples/gallery/julia)
julia --project=. -e 'using Pkg; Pkg.instantiate()'
julia --project=. 01_line.jl
```

The 3D scripts render off screen. On a laptop they use the GPU. On a headless Linux machine
(a cluster or CI), PyVista needs OSMesa or EGL (`apt install libosmesa6`), and GLMakie needs a
virtual display (`xvfb-run julia --project=. 04_tracer_3d.jl`).

### Using real data

To use your own data, replace the synthetic arrays. The plotting calls stay the same. For
example, in (5) you would use ETOPO bathymetry and BedMachine ice-surface elevation interpolated
to the `lon`/`lat` grid.
