# IR A/C controller v1: build notes

Board: 44 x 30 mm, 2 layers, 1.6 mm, through-hole only. Case: 50 x 67 x 19 mm, two printed parts.

## Order the PCB (JLCPCB or PCBWay)
Easiest: order it from the [PCBWay shared project](https://www.pcbway.com/project/shareproject/W718895AS1F2_ir_ac_gerbers_d2eccb0d.html).

Or, at any fab:
1. Upload `pcb/ir-ac-gerbers.zip`. Defaults are fine: 2 layers, 1.6 mm, HASL, any colour, qty 5.
2. No assembly, no stencil.

## Parts per board
| Ref | Part | Notes |
|---|---|---|
| U1 | ESP32-C3 Super Mini | On 2 x 8 male headers, **face up**, USB-C at the board edge marked USB-C. Check that its printed 5V/GND/3V3 line up with the board's labels before soldering. |
| D1, D2 | 940 nm 5 mm IR LED (ADA388) | In series. Long leg (anode) to the round pad, flat side/short leg to the square pad marked K. Leave about 2 mm of leg above the board so the domes reach the front holes. |
| Q1 | S8050 | Flat face toward the word "flat" (E B C left to right). |
| R1 | 1 kΩ | |
| R2 | 10 kΩ | Holds the LEDs off while the ESP32 boots. |
| R3 | 20–22 Ω | About 100 mA through both LEDs. 33–47 Ω also works, with less range. |
| U2 | TSOP38238 | Lens toward the word "lens". After soldering, fold it back toward the top edge so the lens faces out of the front window. |
| J2 | SHT40 wires | Solder 4 wires straight to J2 and to the SHT40 pads (VCC, GND, SCL, SDA, same order). No plug: there's no room for Dupont housings. About 6 cm. |

## Case
- Print the shell front face down and the base flat. PLA or PETG, 0.2 mm layers, no supports.
- Screw the base to the wall (2 countersunk ~3.5 mm screws) or use foam tape.
- Board sits on the 3 standoffs with M2 x 5 self-tapping screws.
- The SHT40 screws onto 2 standoffs in the bottom-right chamber (M2 x 5), pads at the top. Solder its 4 wires to J2 first: the shelf notch is open at the back, so the shell slides down over the wires. Then fit the TPU wire gland (case/ir-ac-case-gland.stl) over the wires in the notch, or use Blu-Tack, so warm air from the ESP32 doesn't leak into the sensor chamber.
- The USB-C cable goes out the notch in the bottom. A right-angle or slim USB-C plug fits best.
- Close with 4 x M2 x 12 self-tapping screws from the front (socket or pan head).
- Mount it where it can see the A/C's front panel, within about 5 m.
