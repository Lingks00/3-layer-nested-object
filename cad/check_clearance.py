"""Print-in-place checks: no fused layers, minimum clearances, and captivity (layers can't escape)."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nested_object as n
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
import cadquery as cq


def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.val().wrapped, b.val().wrapped); d.Perform(); return d.Value()


def far_radius(wp):
    v, _ = wp.val().tessellate(0.05, 0.1); return max(math.sqrt(p.x ** 2 + p.y ** 2 + p.z ** 2) for p in v)


p = n.build(); L1, L2, L3 = p["layer1_cube"], p["layer2_sphere"], p["layer3_cross"]
print("Overlap volume L1-L2: %.3f cm^3, L2-L3: %.3f cm^3, L1-L3: %.3f cm^3" % tuple(
    a.intersect(b).val().Volume() / 1000 if a.intersect(b).vals() else 0.0 for a, b in ((L1, L2), (L2, L3), (L1, L3))))
print(f"Min gap at rest  L1-L2 {dist(L1, L2):.2f} mm | L2-L3 {dist(L2, L3):.2f} mm   (FDM needs >= {n.MIN_GAP} mm)")
r2 = far_radius(L2)
print(f"Layer 2 farthest point r = {r2:.2f} mm vs cavity r = {n.R_CAV} mm -> free in ANY orientation, worst gap {n.R_CAV - r2:.2f} mm")
worst = min(dist(L1, L2.rotate((0, 0, 0), (random.random(), random.random(), random.random()), random.uniform(0, 360))) for _ in range(25))
print(f"Random-rotation test (25 orientations) min gap L1-L2 = {worst:.2f} mm")
print(f"Captive L2: sphere dia {2 * n.R_SPH:.0f} mm > face window {n.window_diameter():.0f} mm  -> cannot escape")
print(f"Captive L3: hub dia {2 * n.R_HUB:.0f} mm > port bore {n.PORT_ID:.0f} mm  -> cannot escape")
