# Gallery 4: 3D surfaces in Cartesian space: bathymetry and nested tracer isosurfaces.
#
# Modeled on the lab's Brazil Basin tracer-release animation: a tracer blob spreads over rough
# ridge-flank topography and up a canyon. GLMakie (OpenGL) does the 3D rendering; set the camera
# with CAMERA below.
#
#   julia --project=. 04_tracer_3d.jl    # from examples/gallery/julia
using GLMakie, Meshing, OCDStyle
using GeometryBasics: TriangleFace

set_theme!(ocd_theme(:slides))
OUT = joinpath(@__DIR__, "..", "images")

const VERTICAL_EXAGGERATION = 10
# Camera: where it sits, where it looks, and which way is up, in (x [km], y [km], z [km]) after
# vertical exaggeration. The same numbers as the Python version.
const CAMERA = (eye = Vec3f(-95, -150, 60), lookat = Vec3f(100, 60, -40), up = Vec3f(0, 0, 1))

# --- Synthetic data (same formulas as python/04_tracer_3d.py) -----------------------------
"""Seafloor height [km]: a ridge flank with ridge-parallel abyssal hills and a canyon."""
function seafloor_height(x, y)
    flank = -5.0 + 2.6 * (x / 200)^2
    hills = (0.08 + 0.22x / 200) * (sin(2π * x / 13 + 1.5sin(2π * y / 47)) +
                                    0.6sin(2π * x / 7.3 + 2π * y / 29) + 0.4cos(2π * x / 31 - 2π * y / 19))
    canyon = (0.2 + 1.0x / 200) * exp(-((y - 60 - 6sin(2π * x / 90)) / 6)^2)
    return flank + hills - canyon
end

x = range(0, 200; length = 401)  # km, eastward up the ridge flank
y = range(0, 120; length = 241)  # km
zb = [seafloor_height(xi, yi) for xi in x, yi in y]

xg, yg, z = x[1:2:end], y[1:2:end], range(-5.4, -1.8; length = 91)
function tracer(x, y, z)
    xc = 60 + 15(z + 4.0)                       # the blob's center shears eastward with height
    yc = 62 + 8sin(2π * (x - 60) / 80)          # and meanders north-south
    blob = exp(-((x - xc) / 16)^2 - ((y - yc) / 13)^2 - ((z + 4.0) / 0.3)^2)
    floor = seafloor_height(x, y)
    axis = exp(-((y - 60 - 6sin(2π * x / 90)) / 5)^2)
    plume = 0.06axis * exp(-((z - floor - 0.3) / 0.25)^2) * exp(-((x - 110) / 45)^2)
    return (blob + plume) * 0.5 * (1 + tanh((z - floor) / 0.04))   # none inside the seafloor
end
logc = [log10(max(tracer(xi, yi, zi), 1e-12)) for xi in xg, yi in yg, zi in z]

# --- Isosurfaces: crisp triangle meshes from marching cubes, like VTK's contour filter ------
levels = [-3, -2, -1]  # log-spaced, as in the BBTRE animation
isosurfaces = map(levels) do level
    vertices, faces = isosurface(logc, MarchingCubes(iso = level, reduceverts = true), xg, yg,
        VERTICAL_EXAGGERATION .* z)
    (Point3f.(vertices), TriangleFace.(faces))
end

# --- Render -------------------------------------------------------------------------------
# The 3D scene fills the figure, as in VTK; the colorbar and title sit on top of it.
tracer_cmap = cgrad([colorant"#DCD3EA", COLORS.mix])
fig = Figure(size = (800, 450), backgroundcolor = :white, figure_padding = 0)
ls = LScene(fig[1, 1]; show_axis = false)
surface!(ls, x, y, VERTICAL_EXAGGERATION .* zb; color = fill(colorant"#D2B262", size(zb)),
    specular = 0.25, shininess = 20f0)
for (level, (vertices, faces)) in zip(levels, isosurfaces)
    mesh!(ls, vertices, faces; color = get(tracer_cmap, (level + 3) / 2), alpha = 0.45, transparency = true)
end
# The colorbar sits where the Python version's scalar bar is: at 88% of the width, middle half of the height
Colorbar(fig; bbox = BBox(704, 718, 112, 338), colormap = tracer_cmap, limits = (-3, -1), ticks = -3:-1,
    ticklabelsize = 12)
Label(fig, "log₁₀ tracer"; bbox = BBox(661, 761, 342, 358), fontsize = 12)  # title on top, as in VTK
Label(fig[1, 1], "Seafloor and tracer isosurfaces (vertical exaggeration $(VERTICAL_EXAGGERATION)×)";
    halign = :left, valign = :top, padding = (4, 0, 0, 4), fontsize = 12, tellwidth = false, tellheight = false)
cam = cam3d!(ls.scene; fov = 30, center = false)
update_cam!(ls.scene, cam, CAMERA.eye, CAMERA.lookat, CAMERA.up)
save(joinpath(OUT, "julia_04_tracer_3d.png"), fig; px_per_unit = 2)
