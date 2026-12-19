import cadquery as cq, sys
T = 2.0                       # wall thickness
IW, IH = 46.0, 63.0           # inner width/height
OW, OH = IW + 2*T, IH + 2*T   # 50 x 67
D = 19.0                      # total depth (wall to front face)
FZ = D - T                    # inner face of front wall (Z)
BASE_T = 2.0
CL = 0.25                     # base-to-shell clearance

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, y0, z0))
def cyl(x, y, r, z0, z1):
    return cq.Workplane("XY").circle(r).extrude(z1-z0).translate((x, y, z0))

# inner coords -> outer coords
def I(x, y): return (x + T, y + T)

# PCB placement: board (bx,by) [y down] -> inner (X, Y)
PCB_Y_TOP = 55.0
def B(bx, by): return I(1.0 + bx, PCB_Y_TOP - by)

# ---------------- shell (front + sides, open back) ----------------
shell = box(0, OW, 0, OH, 0, D).cut(box(T, OW-T, T, OH-T, -1, FZ))
shell = shell.edges("|Z").fillet(3.0)
try:
    shell = shell.faces(">Z").edges().fillet(1.0)
except Exception:
    pass

# divider (USB tunnel | sensor chamber) and shelf (chamber | PCB area), from front wall back to base
x0, y0 = I(20, 8); x1, y1 = I(22, 24)
shell = shell.union(box(x0, x1, y0, y1, BASE_T + CL, FZ + 0.01))
x0, y0 = I(20, 22); x1, y1 = I(IW, 24)
shelf = box(x0, x1, y0, y1, BASE_T + CL, FZ + 0.01)
# wire slot through the shelf under J2 (board x 22.5..30.1)
wx0, _ = B(21.5, 0); wx1, _ = B(31.2, 0)
shelf = shelf.cut(box(wx0, wx1, y0 - 1, y1 + 1, 7.0, 13.0))
shell = shell.union(shelf)

# USB notch in the bottom wall (open to the back edge), under the module USB-C
ux, _ = B(10.0, 0)
shell = shell.cut(box(ux - 7.0, ux + 7.0, -1, T + 0.5, -1, FZ - 0.5))

# front openings: LEDs (5.4 mm), TSOP window, front screw holes
for by in (5.0, 13.5):
    x, y = B(36.0, by)
    shell = shell.cut(cyl(x, y, 2.7, FZ - 1, D + 1))
tx0, ty0 = B(22.4, 4.0); tx1, ty1 = B(30.0, -3.5)
shell = shell.cut(box(tx0, tx1, ty0, ty1, FZ - 1, D + 1))

POSTS = [I(4, 59), I(IW-4, 59), I(21, 4), I(IW-3.5, 3.5)]
for (x, y) in POSTS:
    shell = shell.cut(cyl(x, y, 1.6, FZ - 1, D + 1))            # 3.2 clearance for M2.5/M3
    shell = shell.cut(cyl(x, y, 3.0, D - 1.2, D + 1))           # shallow counterbore for screw head

# vents: sensor chamber front, bottom, right side
cx0, _ = I(25, 0); cx1, _ = I(IW - 3, 0)
for yy in (4, 8, 12, 16):
    _, y = I(0, yy)
    shell = shell.cut(box(cx0, cx1, y - 0.8, y + 0.8, FZ - 1, D + 1))
for zz in (6, 10, 14):
    shell = shell.cut(box(cx0, cx1, -1, T + 1, zz - 0.8, zz + 0.8))
for yy in (5, 9, 13, 17):
    _, y = I(0, yy)
    shell = shell.cut(box(OW - T - 1, OW + 1, y - 0.8, y + 0.8, 4.5, FZ - 1.5))
# top vents over the PCB area (heat goes out the top, away from the sensor)
for zz in (6, 10, 14):
    shell = shell.cut(box(I(10, 0)[0], I(IW - 10, 0)[0], OH - T - 1, OH + 1, zz - 0.8, zz + 0.8))

# ---------------- base plate (screws to the wall) ----------------
base = box(T + CL, OW - T - CL, T + CL, OH - T - CL, 0, BASE_T)
base = base.edges("|Z").fillet(2.75)   # matches the shell's 3 mm inner corners minus clearance
for (x, y) in POSTS:
    base = base.union(cyl(x, y, 3.0, BASE_T - 0.01, FZ - 0.2))
    base = base.cut(cyl(x, y, 1.1, BASE_T, FZ))                 # 2.2 pilot for M2.5 self-tapping
# PCB standoffs (board holes)
for (bx, by) in [(3.0, 3.0), (41.5, 2.5), (41.5, 27.5)]:
    x, y = B(bx, by)
    base = base.union(cyl(x, y, 2.75, BASE_T - 0.01, BASE_T + 4.0))
    base = base.cut(cyl(x, y, 1.1, BASE_T, BASE_T + 4.1))
# SHT40 cradle: two rails with grooves, board 14 wide x 17 tall x ~1.6, slides in from the top
scx, _ = I(31.5, 0)
for side in (-1, 1):
    rx = scx + side * 7.05
    rail = box(rx - 1.05, rx + 1.05, I(0, 1.0)[1], I(0, 19.0)[1], BASE_T - 0.01, BASE_T + 6.0)
    gx0 = scx + side * 7.25 - (0.0 if side > 0 else 0.0)
    groove = box(min(scx + side*6.0, scx + side*7.3), max(scx + side*6.0, scx + side*7.3),
                 I(0, 2.0)[1], I(0, 20.0)[1], BASE_T + 3.0, BASE_T + 4.9)
    base = base.union(rail).cut(groove)
# stop at the bottom of the cradle
base = base.union(box(scx - 8.1, scx + 8.1, I(0, 1.0)[1], I(0, 2.0)[1], BASE_T - 0.01, BASE_T + 6.0))
# wall screw holes, countersunk for ~3.5 mm screws
for (ix, iy) in [(11, 12), (32, 40)]:
    x, y = I(ix, iy)
    base = base.cut(cyl(x, y, 2.0, -1, BASE_T + 1))
    base = base.cut(cq.Workplane("XY").circle(2.0).workplane(offset=1.5).circle(3.6).loft().translate((x, y, 0.55)))

out = sys.argv[1]
cq.exporters.export(shell, f"{out}/ir-ac-case-shell.stl", tolerance=0.02, angularTolerance=0.1)
cq.exporters.export(base, f"{out}/ir-ac-case-base.stl", tolerance=0.02, angularTolerance=0.1)
cq.exporters.export(shell, f"{out}/ir-ac-case-shell.step")
cq.exporters.export(base, f"{out}/ir-ac-case-base.step")
bb = shell.val().BoundingBox(); print("shell", round(bb.xlen,2), round(bb.ylen,2), round(bb.zlen,2), shell.val().isValid())
bb = base.val().BoundingBox(); print("base", round(bb.xlen,2), round(bb.ylen,2), round(bb.zlen,2), base.val().isValid())
