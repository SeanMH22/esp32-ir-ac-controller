"""TPU wire gland for the shelf notch (sensor chamber | PCB area).

Print in TPU (95A), flat on its flange. It slips over the sensor wires (bundled in heat-shrink)
through a slit from the bottom edge, then the shell slides down over it. The base plate
holds it in from below; the flange sits against the sensor side of the shelf.
Case coordinates match case.py (notch X 25..39, shelf Y 24..26, base top Z 2).
"""
import sys
import cadquery as cq

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, y0, z0))

NX0, NX1 = 25.0, 39.0        # notch in the shelf
SY0, SY1 = 24.0, 26.0        # shelf faces (sensor side is SY0)
Z0, NZ1 = 2.0, 13.0          # base top .. notch roof
FIT = 0.05                   # TPU squeezes, so only a token gap
WIRE_Z = 8.0                 # wire height (J2 pads ~7.6, SHT40 pads ~7)
BUNDLE_D = 4.0               # 4 wires in heat-shrink (measure yours; TPU grips ~0.3 mm under)
SLIT = 0.5

core = box(NX0 + FIT, NX1 - FIT, SY0 - 0.5, SY1 + 0.3,   # runs into the flange so they are one solid
            Z0 + 0.05, NZ1 - FIT)   # slightly proud on the PCB side
flange = box(NX0 - 0.6, NX1 + 1.5, SY0 - 1.0, SY0 - 0.02,   # left edge clears the divider (X 22..24)
              Z0 + 0.05, NZ1 + 1.5)
g = core.union(flange)
cx = (NX0 + NX1) / 2
# one round hole for the 4 wires bundled in heat-shrink, with a slit up from the bottom edge
hole = cq.Workplane("XZ").center(cx, WIRE_Z).circle(BUNDLE_D / 2).extrude(-10).translate((0, SY0 - 3, 0))
slit = box(cx - SLIT / 2, cx + SLIT / 2, SY0 - 3, SY1 + 3, Z0 - 1, WIRE_Z)
g = g.cut(hole).cut(slit)

out = sys.argv[1]
cq.exporters.export(g, f"{out}/ir-ac-case-gland.stl", tolerance=0.02, angularTolerance=0.1)
cq.exporters.export(g, f"{out}/ir-ac-case-gland.step")
bb = g.val().BoundingBox(); print("solids", len(g.solids().vals())); print("gland", round(bb.xlen,2), round(bb.ylen,2), round(bb.zlen,2), g.val().isValid())
