# Bill of materials: IR A/C controller v1

Quantities are **per controller**. Prices are what was paid at Core Electronics in December 2026 (AUD), split per controller where a part comes in a pack.

## Electronics

| Ref | Qty | Part | Value / spec | Source (SKU) | Unit price | Per controller |
|---|---|---|---|---|---|---|
| U1 | 1 | ESP32-C3 Super Mini | USB-C, 16 pins | already owned | | |
| – | 2 | Male pin header, 1 x 8, 2.54 mm | usually supplied with the Super Mini | already owned | | |
| D1, D2 | 2 | IR LED, 5 mm, 940 nm | in series | Adafruit ADA388 (25-pack, $15.35) | $0.61 | $1.23 |
| Q1 | 1 | NPN transistor S8050, TO-92 | E-B-C | DFRobot FIT0322 (170-pack, $5.88) | $0.03 | $0.03 |
| R1 | 1 | Resistor, ¼ W axial | 1 kΩ | already owned | | |
| R2 | 1 | Resistor, ¼ W axial | 10 kΩ | already owned | | |
| R3 | 1 | Resistor, ¼ W axial | 20–22 Ω (33–47 Ω works, less range) | already owned | | |
| U2 | 1 | IR receiver TSOP38238, 38 kHz | OUT-GND-VS | Adafruit ADA157 | $3.65 | $3.65 |
| S1 | 1 | Fermion SHT40 temperature/humidity breakout | I2C 0x44, 3.3 V | DFRobot SEN0428 | $14.02 | $14.02 |
| J2 | 4 | Hook-up wire, ~6 cm | sensor to board, soldered both ends | already owned | | |
| PCB | 1 | IR A/C v1 carrier board | 44 x 30 mm, 2-layer, 1.6 mm | PCBWay, `pcb/ir-ac-gerbers.zip` (5 per order) | | |

## Case and mounting

| Qty | Part | Notes |
|---|---|---|
| 1 | Case shell | `case/ir-ac-case-shell.stl`, print front face down |
| 1 | Case base | `case/ir-ac-case-base.stl`, print flat |
| 5 | M2 x 5 mm self-tapping screw | 3 for the PCB, 2 for the SHT40 (longer bottoms out in the 4 mm standoffs) |
| 4 | M2 x 12 mm self-tapping screw, socket or pan head | shell to base, from the front (14 mm max) |
| 2 | ~3.5 mm countersunk screw + wall plug | base to wall (or foam tape) |

## Power

| Qty | Part | Notes |
|---|---|---|
| 1 | 5 V USB power supply, ≥ 500 mA | already owned |
| 1 | USB-C cable | right-angle or slim plug fits the bottom notch best |

**Bought parts per controller: about $19**, plus the PCB, filament and screws.
