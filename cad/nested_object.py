"""
3-layer nested object, print-in-place (rebuild of my MECH6034 Fusion 360 design in CadQuery).

Layer 1  cube with a spherical cavity that opens as a round window on each face
Layer 2  hollow sphere with six tubular ports on the axes (captive: bigger than the cube windows)
Layer 3  three-axis cross of hexagonal bars through the ports, locked by a central hub
         (captive: the hub is bigger than the port bores)

No assembly after printing and no way to take it apart. Units: mm.
Run:  python nested_object.py   -> STEP / STL per layer + combined, in ../exports
"""
from pathlib import Path
import math
import cadquery as cq

# ---------------- parameters ----------------
CUBE = 80.0            # outer cube edge
R_CAV = 50.0           # layer-1 spherical cavity  -> face windows of diameter 2*sqrt(R_CAV^2 - (CUBE/2)^2)
EDGE_FILLET = 3.0
R_SPH = 44.0           # layer-2 sphere outer radius
SPH_WALL = 5.0
PORT_OD, PORT_ID = 36.0, 26.0
PORT_TIP = 46.0        # radial reach of the port tubes (kept inside the cavity when the sphere turns)
HEX_AF = 12.0          # layer-3 hex bar across-flats
BAR_TIP = 42.0         # radial reach of the bars
R_HUB = 16.0           # layer-3 hub radius (> PORT_ID/2 so it can't escape)
MIN_GAP = 0.5          # minimum print-in-place clearance for FDM

AXES = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]


def window_diameter():
    return 2 * math.sqrt(R_CAV ** 2 - (CUBE / 2) ** 2)


def along(axis, wp_builder):
    """Build something along +Z then rotate it onto `axis`."""
    s = wp_builder()
    if axis == (1, 0, 0):
        return s.rotate((0, 0, 0), (0, 1, 0), 90)
    if axis == (0, 1, 0):
        return s.rotate((0, 0, 0), (1, 0, 0), -90)
    return s


def layer1():
    cube = cq.Workplane("XY").box(CUBE, CUBE, CUBE)
    try:
        cube = cube.edges().fillet(EDGE_FILLET)
    except Exception:
        pass
    return cube.cut(cq.Workplane("XY").sphere(R_CAV))


def layer2():
    shell = cq.Workplane("XY").sphere(R_SPH)
    for ax in AXES:
        shell = shell.union(along(ax, lambda: cq.Workplane("XY").circle(PORT_OD / 2).extrude(PORT_TIP, both=True)))
    shell = shell.cut(cq.Workplane("XY").sphere(R_SPH - SPH_WALL))          # hollow centre (tubes trimmed to the outside)
    for ax in AXES:
        shell = shell.cut(along(ax, lambda: cq.Workplane("XY").circle(PORT_ID / 2).extrude(PORT_TIP + 5, both=True)))
    return shell


def layer3():
    hub = cq.Workplane("XY").sphere(R_HUB)
    for ax in AXES:
        bar = along(ax, lambda: cq.Workplane("XY").polygon(6, HEX_AF / math.cos(math.pi / 6)).extrude(BAR_TIP, both=True))
        try:
            bar = bar.edges("not |Z").chamfer(0.8) if ax == (0, 0, 1) else bar
        except Exception:
            pass
        hub = hub.union(bar)
    return hub


def build():
    return {"layer1_cube": layer1(), "layer2_sphere": layer2(), "layer3_cross": layer3()}


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "exports"; out.mkdir(exist_ok=True)
    parts = build()
    asm = cq.Assembly()
    for k, v in parts.items():
        asm.add(v, name=k)
        cq.exporters.export(v, str(out / f"{k}.stl"), tolerance=0.05, angularTolerance=0.1)
    asm.export(str(out / "3_layer_nested_object.step"))
    combined = parts["layer1_cube"].union(parts["layer2_sphere"], clean=False).union(parts["layer3_cross"], clean=False)
    cq.exporters.export(combined, str(out / "3_layer_nested_object.stl"), tolerance=0.05, angularTolerance=0.1)
    print(f"face window diameter {window_diameter():.1f} mm")
    for k, v in parts.items():
        print(f"{k:14s} {v.val().Volume() / 1000:6.1f} cm^3")
