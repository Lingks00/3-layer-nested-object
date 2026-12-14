<div align="center">

# 3-Layer Nested Object

**Three captive layers, printed as one piece: no assembly after printing, and impossible to take apart.**

<img src="https://img.shields.io/badge/Fusion%20360-F57C00?style=flat&logo=autodesk&logoColor=white" /> <img src="https://img.shields.io/badge/CadQuery-374151?style=flat" /> <img src="https://img.shields.io/badge/Additive_Manufacturing-7C3AED?style=flat" /> <img src="https://img.shields.io/badge/DfAM-2563EB?style=flat" /> <img src="https://img.shields.io/badge/Product_Design-059669?style=flat" />

*MECH6034 Computer-Aided Product Development (2023) · MSc Innovative Design & Technology · The University of Hong Kong · by **Lau Ling Kei***

<img src="docs/original/fusion_render.png" alt="3-layer nested object, Fusion 360 render" width="760" />

</div>

---

## The brief

Design an innovative **nested object with at least three loops**, in the tradition of Chinese puzzle balls. It must come off the 3D printer already assembled, and it must not be possible to take it apart. Then choose between **FDM and SLA**, and justify a **build orientation**.

## The design

<table>
<tr>
<td width="33%" align="center"><img src="docs/original/layer1_cube.png" /><br/><b>Layer 1: cube</b><br/><sub>An 80 mm cube with a spherical cavity that breaks out as a round window on every face</sub></td>
<td width="33%" align="center"><img src="docs/original/layer2_sphere.png" /><br/><b>Layer 2: ported sphere</b><br/><sub>A hollow sphere with six tubular ports on the axes</sub></td>
<td width="33%" align="center"><img src="docs/original/layer3_cross.png" /><br/><b>Layer 3: hex cross</b><br/><sub>A three-axis cross of hexagonal bars through the ports, locked by a central hub</sub></td>
</tr>
</table>

**How it stays captive**
- The sphere (88 mm) is **larger than the cube's 60 mm windows**, so it can turn but never leave.
- The hub (32 mm) is **larger than the 26 mm port bores**, so the cross is trapped inside the sphere, with its bars poking out of the ports.
- Each layer is visible from every side: geometric outside, round in the middle, sharp hexagonal core. The contrast between square, circle and hexagon is the visual idea.

<table>
<tr>
<td width="55%"><img src="docs/original/fusion_workspace.png" /><br/><sub>Original model in Fusion 360</sub></td>
<td width="45%"><img src="docs/original/fusion_top_view.png" /><br/><sub>Fusion 360 top view</sub></td>
</tr>
</table>

## Manufacturing decisions

**Process: FDM, with a second extruder for soluble support.**
- The object is symmetric, so it builds layer by layer without trouble. Sphere surfaces are largely self-supporting.
- The inner layers float inside the outer ones while printing. A dual-nozzle FDM printer can print them on **water-soluble support** that dissolves out afterwards. Support trapped inside a captive part is otherwise almost impossible to remove.
- FDM is cheaper, simpler and gives tougher parts than SLA. This object doesn't need SLA's fine detail, and SLA resin is toxic before curing, slower and more expensive.

**Orientation: Z-up, as modelled.**
- It reduces trapped support volume, keeps the staircase effect off the curved surfaces, and puts the stronger in-plane layer direction along the cube walls.

<img src="renders/print_orientation.png" alt="Print orientation" width="520" />

## Rebuilt in CadQuery, with checks

The original Fusion file wasn't available, so I **rebuilt the design parametrically** ([`cad/nested_object.py`](cad/nested_object.py)) to export print-ready files and verify that the print-in-place geometry actually works ([`cad/check_clearance.py`](cad/check_clearance.py)):

| Check | Result |
|---|---|
| Layers fused together? | **No**: 0 overlap volume between any pair |
| Clearance at rest | 6.0 mm (cube ↔ sphere), 6.1 mm (sphere ↔ cross) |
| Worst-case clearance as the sphere turns (25 random orientations) | **0.6 mm**, above the 0.5 mm FDM print-in-place minimum, so it never binds |
| Sphere captive? | Ø88 mm sphere vs Ø60 mm windows: **yes** |
| Cross captive? | Ø32 mm hub vs Ø26 mm bores: **yes** |

<table>
<tr>
<td width="50%"><img src="renders/cutaway.png" /><br/><sub>Cut-away: the hub and cross locked inside the sphere</sub></td>
<td width="50%"><img src="renders/exploded_layers.png" /><br/><sub>The three layers (shown apart for clarity; they're printed nested)</sub></td>
</tr>
</table>

## Files

```
cad/nested_object.py      parametric model: cube size, cavity, port and hub sizes, minimum gap
cad/check_clearance.py    overlap, clearance and captivity checks
cad/render.py             renders (PyVista)
exports/                  3_layer_nested_object.step, one STL per layer, 3_layer_nested_object.stl (all layers, print-ready)
docs/original/            original Fusion 360 screenshots and render (2023)
renders/                  images above
```

```bash
pip install cadquery pyvista
python cad/nested_object.py && python cad/check_clearance.py
```

## License

© 2023 Lau Ling Kei. All rights reserved. Shared for portfolio viewing only; see [LICENSE](LICENSE).
