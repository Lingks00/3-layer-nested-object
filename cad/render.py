"""PyVista renders: hero, cut-away, exploded layers, and print orientation on the build plate."""
import sys
from pathlib import Path
import numpy as np
import pyvista as pv

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import nested_object as n

OUT = HERE.parent / "renders"; OUT.mkdir(exist_ok=True)
COL = {"layer1_cube": "#ebe7df", "layer2_sphere": "#2b2f36", "layer3_cross": "#c0603f"}


def to_pv(wp, tol=0.08):
    v, t = wp.val().tessellate(tol, 0.15)
    pts = np.array([(p.x, p.y, p.z) for p in v]); faces = np.hstack([np.full((len(t), 1), 3), np.array(t)]).ravel()
    return pv.PolyData(pts, faces).compute_normals(split_vertices=True, feature_angle=35)


def plotter(size=(1500, 1150), floor_z=-40.5):
    pl = pv.Plotter(off_screen=True, window_size=size, lighting="none")
    pl.set_background("#f4f5f7", top="#ffffff")
    pl.add_light(pv.Light(position=(250, -300, 400), focal_point=(0, 0, 0), intensity=0.85))
    pl.add_light(pv.Light(position=(-300, 200, 150), focal_point=(0, 0, 0), intensity=0.35))
    pl.add_light(pv.Light(light_type="headlight", intensity=0.25))
    pl.add_mesh(pv.Plane(center=(0, 0, floor_z), direction=(0, 0, 1), i_size=600, j_size=600), color="#e6e8ec", ambient=0.3)
    return pl


def add(pl, m, c, op=1.0):
    pl.add_mesh(m, color=c, opacity=op, smooth_shading=True, specular=0.3, specular_power=30, ambient=0.18, diffuse=0.85)


def shot(pl, path, cam):
    pl.camera_position = cam; pl.enable_anti_aliasing("ssaa"); pl.screenshot(str(path)); pl.close()


CAM = [(190, -230, 150), (0, 0, 0), (0, 0, 1)]

if __name__ == "__main__":
    parts = n.build(); meshes = {k: to_pv(v) for k, v in parts.items()}

    pl = plotter()
    for k, m in meshes.items():
        add(pl, m, COL[k])
    shot(pl, OUT / "hero.png", CAM)

    pl = plotter()                                     # cut-away: remove the -Y half of layers 1 and 2
    for k, m in meshes.items():
        mm = m if k == "layer3_cross" else m.clip(normal=(0, 1, 0), origin=(0, 0, 0), invert=False)
        add(pl, mm, COL[k])
    shot(pl, OUT / "cutaway.png", [(150, -250, 130), (0, 0, 0), (0, 0, 1)])

    pl = plotter((1700, 1000), floor_z=-40.5)           # exploded: layers side by side
    for (k, m), dx in zip(meshes.items(), (-120, 0, 110)):
        add(pl, m.translate((dx, 0, 0), inplace=False), COL[k])
    shot(pl, OUT / "exploded_layers.png", [(0, -420, 170), (0, 0, 0), (0, 0, 1)])

    pl = plotter(floor_z=-80.0)                         # print orientation: Z-up on the bed, layers in place
    bed = pv.Box(bounds=(-75, 75, -75, 75, -44, -40.6)); add(pl, bed, "#9aa3ad")
    for k, m in meshes.items():
        add(pl, m, COL[k], 0.55 if k == "layer1_cube" else 1.0)
    arrow = pv.Arrow(start=(-70, -70, -40), direction=(0, 0, 1), scale=60); add(pl, arrow, "#f2711c")
    pl.add_point_labels(np.array([[-70, -70, 25]]), ["build direction (Z)"], font_size=16, text_color="#111827",
                        shape_color="white", shape_opacity=0.8, point_size=1, always_visible=True)
    shot(pl, OUT / "print_orientation.png", [(230, -230, 90), (0, 0, -5), (0, 0, 1)])
    print("renders done")
