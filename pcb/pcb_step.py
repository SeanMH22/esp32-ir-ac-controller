# Simplified 3D model of the IR A/C v1 board, for case design. Board coords: x right, y down (KiCad);
# model coords: X = x, Y = 30 - y (Y up), Z up from the board's back face.
import cadquery as cq, sys
W, H, TH = 44.0, 30.0, 1.6
def XY(x, y): return (x, H - y)
def box(cx, cy, z0, sx, sy, sz):
    return cq.Workplane("XY").box(sx, sy, sz).translate((cx, cy, z0 + sz/2))
def cylz(cx, cy, z0, d, h):
    return cq.Workplane("XY").circle(d/2).extrude(h).translate((cx, cy, z0))

# ---- bare board with holes ----
holes = []
LX, RX, Y0 = 2.38, 17.62, 28.6
for i in range(8): holes += [(LX, Y0-2.54*i, 1.0), (RX, Y0-2.54*i, 1.0)]
holes += [(23.5,3.5,0.8),(26.04,3.5,0.8),(28.58,3.5,0.8)]
for y in (5.0,13.5): holes += [(34.73,y,0.9),(37.27,y,0.9)]
holes += [(23.5,10,0.8),(26.04,10,0.8),(28.58,10,0.8)]
for y in (16.5,20.0,23.5): holes += [(21.0,y,0.8),(31.16,y,0.8)]
holes += [(22.5+2.54*i,28.0,1.0) for i in range(4)]
holes += [(3.0,3.0,2.7),(41.5,2.5,2.7),(41.5,27.5,2.7)]
board = cq.Workplane("XY").box(W, H, TH, centered=False)
for (x, y, d) in holes:
    board = board.cut(cylz(*XY(x, y), -1, d, TH + 2))

parts = []
Z = TH
# ---- ESP32-C3 Super Mini on male headers ----
hdr = None
for x in (LX, RX):
    cx, cy = XY(x, Y0 - 2.54*3.5)
    h = box(cx, cy, Z, 2.5, 20.32, 2.5)
    hdr = h if hdr is None else hdr.union(h)
for x in (LX, RX):
    for i in range(8):
        hdr = hdr.union(box(*XY(x, Y0-2.54*i), Z - 3.0, 0.64, 0.64, 3.0 + 2.5 + 1.0 + 1.5))
parts.append(("headers", hdr, (0.1,0.1,0.1)))
mz = Z + 2.5
mcx, mcy = XY(10.0, 29.73 - 22.52/2)
parts.append(("esp32c3_supermini_pcb", box(mcx, mcy, mz, 18.0, 22.52, 1.0), (0.1,0.2,0.6)))
parts.append(("esp32c3_chip", box(*XY(10.0, 19.0), mz + 1.0, 5.0, 5.0, 0.9), (0.15,0.15,0.15)))
parts.append(("antenna", box(*XY(10.0, 8.6), mz + 1.0, 6.0, 1.8, 0.8), (0.6,0.6,0.6)))
parts.append(("usb_c", box(*XY(10.0, 29.73 - 3.65 + 0.6), mz + 1.0, 8.94, 7.3, 3.2), (0.75,0.75,0.75)))

# ---- IR LEDs, 2 mm above the board ----
for y in (5.0, 13.5):
    cx, cy = XY(36.0, y)
    led = cylz(cx, cy, Z + 2.0, 5.8, 1.0).union(cylz(cx, cy, Z + 3.0, 5.0, 5.6))
    led = led.union(cq.Workplane("XY").sphere(2.5).translate((cx, cy, Z + 8.6)).intersect(box(cx, cy, Z + 8.6, 6, 6, 3)))
    for dx in (-1.27, 1.27):
        led = led.union(box(cx + dx, cy, Z - 3.0, 0.5, 0.5, 5.0))
    parts.append((f"ir_led_{'D1' if y == 5.0 else 'D2'}", led, (0.55,0.55,0.75)))

# ---- TSOP38238, folded back toward the top edge, lens facing up (out of the case) ----
cx, cy = XY(26.04, 3.5)
tsop = box(cx, cy + 3.6, Z + 1.2, 5.6, 6.0, 2.8)
tsop = tsop.union(cq.Workplane("XY").sphere(1.6).translate((cx, cy + 4.2, Z + 4.0)).intersect(box(cx, cy + 4.2, Z + 4.0, 4, 4, 2)))
for dx in (-2.54, 0, 2.54):
    tsop = tsop.union(box(cx + dx, cy, Z - 3.0, 0.45, 0.45, 5.0)).union(box(cx + dx, cy + 0.6, Z + 1.6, 0.45, 1.6, 0.45))
parts.append(("tsop38238", tsop, (0.12,0.12,0.12)))

# ---- S8050 (TO-92) ----
cx, cy = XY(26.04, 10.0)
to92 = cq.Workplane("XY").circle(2.4).extrude(4.6).intersect(box(0, -0.6, 0, 5, 3.6, 4.6)).translate((cx, cy, Z + 2.5))
for dx in (-2.54, 0, 2.54):
    to92 = to92.union(box(cx + dx, cy, Z - 3.0, 0.45, 0.45, 5.6))
parts.append(("s8050", to92, (0.12,0.12,0.12)))

# ---- resistors ----
for y, col in ((16.5,(0.6,0.45,0.3)), (20.0,(0.6,0.45,0.3)), (23.5,(0.6,0.45,0.3))):
    cx, cy = XY(26.08, y)
    r = cq.Workplane("YZ").circle(1.25).extrude(6.3).translate((cx - 3.15, cy, Z + 1.25))
    r = r.union(box(cx, cy, Z + 1.0, 10.16, 0.5, 0.5))
    for x in (21.0, 31.16):
        r = r.union(box(*XY(x, y), Z - 3.0, 0.5, 0.5, 4.5))
    parts.append((f"resistor_{y}", r, col))

asm = cq.Assembly(name="ir_ac_v1")
asm.add(board, name="pcb", color=cq.Color(0.05, 0.35, 0.12))
for n, s, c in parts:
    asm.add(s, name=n, color=cq.Color(*c))
out = sys.argv[1]
asm.save(f"{out}/ir-ac-pcb-assembly.step")
cq.exporters.export(board, f"{out}/ir-ac-pcb-board.step")
print("ok")
