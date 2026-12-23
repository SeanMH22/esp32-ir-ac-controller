# Printing the case

Two parts per controller: `case/ir-ac-case-shell.stl` (front cover) and `case/ir-ac-case-base.stl` (wall plate). STEP versions are next to them if you want to edit in CAD.

## Material
- **PLA** is fine indoors, away from direct sun.
- **PETG** if it's going near a window or on a wall that gets sun, or anywhere above about 45 °C. PLA softens and the screw bosses can creep.
- Any colour works. The LEDs and receiver sit behind open holes, so the filament doesn't need to pass IR. A light colour blends in with most walls.

## Settings
| Setting | Value |
|---|---|
| Nozzle | 0.4 mm |
| Layer height | 0.2 mm (0.16 mm for a nicer front face) |
| Walls / perimeters | 3 (makes the screw posts solid) |
| Top / bottom layers | 4 / 4 |
| Infill | 20 % gyroid or grid |
| Supports | **None** |
| Brim | None needed. Add a 3 mm brim to the base if your bed adhesion is marginal. |
| Filament | About 20 g for both parts |

## Orientation
- **Shell: front face down on the bed.** The open back faces up. All the internal walls (sensor chamber, shelf) then print straight up. The slot vents in the top and bottom walls print as short bridges (up to about 26 mm), which any printer with working bridging handles.
- **Base: flat, wall side down.** The posts and standoffs print straight up. The countersinks for the wall screws open upward.
- **Wire gland (`ir-ac-case-gland.stl`): TPU 95A, flat on its flange.** No supports. Print slowly (about 20–25 mm/s) with retraction low or off, as usual for TPU.

## After printing
1. Clean any bridging sag out of the vents with a craft knife.
2. Test-fit the base inside the shell. It's designed with 0.25 mm clearance per side. If it's tight, sand the base edges. If it's loose, a dab of Blu-Tack on a post stops rattles.
3. Screw holes are 1.6 mm pilots for M2 self-tapping screws. Drive each screw in once and back it out before final assembly so it cuts a clean thread. If a screw is very hard to turn, open the pilot to 1.7–1.8 mm.

## Assembly order
1. Screw the base to the wall (2 countersunk ~3.5 mm screws and plugs), or use foam tape.
2. Fit the built board to the 3 standoffs (M2 x 5 self-tapping).
3. Screw the SHT40 to its 2 standoffs (M2 x 5), pads at the top. Its wires, already soldered to J2, sit in the open notch in the shelf; slip the heat-shrunk wire bundle up the slit into the TPU gland's hole, flange toward the sensor. The shell then slides down over the gland, and the base holds it in place. (No TPU? Seal the notch with Blu-Tack instead.)
4. Plug in the USB-C cable through the bottom notch.
5. Fit the shell and close it with 4 x M2 x 12 self-tapping screws from the front.

See [BUILD.md](BUILD.md) for soldering and part orientation, and [BOM.md](BOM.md) for the parts list.
