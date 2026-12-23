# DFRobot Fermion SHT40 breakout (SEN0428), simplified. Measured from DFRobot's pinout drawing,
# scaled to the published 14 x 17 mm size and 10 mm hole pitch.
# Origin: board bottom-left corner, back face at Z=0, pads along the bottom (14 mm) edge, parts on +Z.
import cadquery as cq, sys
W, H, T = 14.0, 17.0, 1.0   # board measured 1.0 mm thick
def box(cx, cy, z0, sx, sy, sz): return cq.Workplane("XY").box(sx, sy, sz).translate((cx, cy, z0 + sz/2))
def cyl(cx, cy, z0, d, h): return cq.Workplane("XY").circle(d/2).extrude(h).translate((cx, cy, z0))
board = cq.Workplane("XY").box(W, H, T, centered=False).edges("|Z").fillet(1.5)
for x in (1.92, 11.89):
    board = board.cut(cyl(x, H - 2.0, -1, 2.2, T + 2))          # M2 mounting holes
pins = [3.12 + 2.54*i for i in range(4)]                       # VCC GND SCL SDA (front view, left to right)
for x in pins:
    board = board.cut(cyl(x, 1.35, -1, 1.0, T + 2))
pads = None
for x in pins:
    p = cyl(x, 1.35, T, 1.7, 0.035).union(cyl(x, 1.35, -0.035, 1.7, 0.035))
    pads = p if pads is None else pads.union(p)
for x in (1.92, 11.89):
    p = cyl(x, H - 2.0, T, 3.8, 0.035).cut(cyl(x, H - 2.0, T - 1, 2.2, 2))
    pads = pads.union(p)
chip = box(6.92, H - 6.23, T, 1.5, 1.5, 0.5)                    # SHT40 DFN 1.5 x 1.5
smd = None
for (cx, cy, sx, sy, sz) in [(6.92, H-2.0, 2.9, 1.3, 1.0),         # SOT-23 top
                             (4.0, H-11.8, 2.9, 1.3, 1.0), (9.85, H-11.8, 2.9, 1.3, 1.0),   # level shifters
                             (4.6, H-2.0, 0.8, 1.6, 0.45), (9.2, H-2.0, 0.8, 1.6, 0.45),
                             (1.75, H-11.8, 0.8, 1.6, 0.45), (6.0, H-11.8, 0.8, 1.6, 0.45),
                             (7.6, H-11.8, 0.8, 1.6, 0.45), (11.9, H-11.8, 0.8, 1.6, 0.45),
                             (6.92, H-8.4, 1.6, 0.8, 0.45)]:
    s = box(cx, cy, T, sx, sy, sz); smd = s if smd is None else smd.union(s)
asm = cq.Assembly(name="fermion_sht40_sen0428")
asm.add(board, name="pcb", color=cq.Color(0.05, 0.05, 0.05))
asm.add(pads, name="pads", color=cq.Color(0.9, 0.7, 0.2))
asm.add(chip, name="sht40", color=cq.Color(0.45, 0.45, 0.45))
asm.add(smd, name="smd_parts", color=cq.Color(0.15, 0.15, 0.15))
asm.save(sys.argv[1] + "/fermion-sht40-sen0428.step")
print("ok")
