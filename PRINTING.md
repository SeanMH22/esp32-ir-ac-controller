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
- **Base: flat, wall side down.** The posts, standoffs and sensor cradle print straight up. The countersinks for the wall screws open upward.

## After printing
1. Clean any bridging sag out of the vents with a craft knife.
2. Test-fit the base inside the shell. It's designed with 0.25 mm clearance per side. If it's tight, sand the base edges. If it's loose, a dab of Blu-Tack on a post stops rattles.
3. Screw holes are 2.2 mm pilots for M2.5 self-tapping screws. Drive each screw in once and back it out before final assembly so it cuts a clean thread. If a screw is very hard to turn, open the pilot to 2.3–2.4 mm.
4. Check that the SHT40 slides into the cradle grooves (1.9 mm wide). If the board is thinner than 1.6 mm and rattles, a sliver of foam tape holds it.

## Assembly order
1. Screw the base to the wall (2 countersunk ~3.5 mm screws and plugs), or use foam tape.
2. Fit the built board to the 3 standoffs (M2.5 x 5 pan-head self-tapping).
3. Slide the SHT40 into the cradle, route its wires through the slot in the shelf, and plug the slot with a dab of hot glue or Blu-Tack.
4. Plug in the USB-C cable through the bottom notch.
5. Fit the shell and close it with 4 x M2.5 x 12 pan-head self-tapping screws from the front.

See [BUILD.md](BUILD.md) for soldering and part orientation, and [BOM.md](BOM.md) for the parts list.
