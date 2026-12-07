"""Render front / side / back (+ optional close-up) previews of a mesh. Z-up input.
Usage: uv run tools/render_views.py mesh.(stl|ply) out.png [closeup.png]"""
import sys
import pyvista as pv

pv.OFF_SCREEN = True
m = pv.read(sys.argv[1]).rotate_x(-90)
kw = dict(scalars="RGB", rgb=True) if "RGB" in m.point_data else dict(color="#b9b4ac")
print("open edges:", m.n_open_edges)


def scene(pl):
    pl.set_background("#2b2d35", top="#4a4e5c")
    pl.add_mesh(m, smooth_shading=True, specular=0.25, **kw)


pl = pv.Plotter(shape=(1, 3), window_size=(1500, 700), border=False)
for i, v in enumerate([(0.25, 0.15, 1), (1, 0.15, -0.2), (-0.2, 0.15, -1)]):  # model front (-Y) is +Z after rotation
    pl.subplot(0, i); scene(pl)
    pl.view_vector(v, viewup=(0, 1, 0)); pl.reset_camera(); pl.camera.zoom(1.35)
pl.screenshot(sys.argv[2])
if len(sys.argv) > 3:
    pl = pv.Plotter(window_size=(900, 1100)); scene(pl)
    pl.camera.focal_point = (0, 23.5, 0); pl.camera.position = (-9, 25.5, 22); pl.camera.up = (0, 1, 0)
    pl.camera.view_angle = 30
    pl.screenshot(sys.argv[3])
