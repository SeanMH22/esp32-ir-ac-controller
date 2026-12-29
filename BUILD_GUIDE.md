# ESP32-C3 IR A/C Controller: Build Guide

## Overview

This build turns an ESP32-C3 Super Mini into a wall-mounted infrared controller for a split-system air conditioner. Home Assistant then sees the A/C as a normal thermostat. The controller also reports room temperature and humidity.

- **What it does:** sends the same IR codes as the A/C’s remote (mode, set temperature, fan, swing). It also decodes the real remote, so you can confirm your model’s protocol.
- **How it works:** two 940 nm IR LEDs, driven by a transistor from 5 V, point at the A/C. A TSOP38238 receiver listens for the remote. An SHT40 sensor in its own vented chamber measures the room. ESPHome runs on the ESP32-C3 and talks to Home Assistant over Wi-Fi.
- **Supported A/Cs:** any brand that ESPHome’s `climate_ir` platforms cover, such as Daikin, Fujitsu, Mitsubishi, Toshiba, LG, Gree and others. Check that your remote’s model is supported before you start.
- **Skill level:** beginner soldering. Everything is through-hole, with 9 parts on a 44 x 30 mm board.
- **Time:** about 1 hour to solder and flash, plus about 3 hours of printing and a week or so to wait for the PCBs.
- **Cost:** about AU$28 per controller (about $19 in parts plus about $9 for the carrier board), plus filament and screws.

The finished case is 50 x 67 x 19 mm and runs from any 5 V USB-C supply.

![The finished board, with the SHT40 sensor wired to J2](images/finished-board.jpg)

*The finished board, with the SHT40 sensor wired to J2.*

## Parts and tools

All quantities are for one controller. The prices are what was paid at Core Electronics in December 2026, in Australian dollars.

### Electronics

| Ref | Qty | Part | Notes | Approx. cost |
| --- | --- | --- | --- | --- |
| U1 | 1 | ESP32-C3 Super Mini | USB-C version, with its 2 x 8 pin headers | $4–6 |
| D1, D2 | 2 | IR LED, 5 mm, 940 nm (Adafruit ADA388) | wired in series | $1.23 |
| Q1 | 1 | NPN transistor S8050, TO-92 (DFRobot FIT0322 pack) | 2N2222 or BC337 also work | $0.03 |
| R1 | 1 | Resistor 1 kΩ, ¼ W | transistor base | – |
| R2 | 1 | Resistor 10 kΩ, ¼ W | keeps the LEDs off at boot | – |
| R3 | 1 | Resistor 20–22 Ω, ¼ W | LED current; 33–47 Ω works, with less range | – |
| U2 | 1 | IR receiver TSOP38238, 38 kHz (Adafruit ADA157) | pins OUT-GND-VS | $3.65 |
| S1 | 1 | Fermion SHT40 temperature/humidity breakout (DFRobot SEN0428) | I2C address 0x44, 14 x 17 x 1.0 mm | $14.02 |
| – | 4 | Thin silicone hook-up wire, about 6 cm each | sensor to board | – |
| – | 1 | Heat-shrink tube, about 4 mm when shrunk | bundles the 4 sensor wires | – |
| PCB | 1 | IR A/C v1 carrier board | [`pcb/ir-ac-gerbers.zip`](pcb/ir-ac-gerbers.zip); usually 5 per order | ~$9 |

### Case and mounting

| Qty | Part | Notes |
| --- | --- | --- |
| 1 | Case shell | [`case/ir-ac-case-shell.stl`](case/ir-ac-case-shell.stl), in PLA or PETG |
| 1 | Case base | [`case/ir-ac-case-base.stl`](case/ir-ac-case-base.stl), in PLA or PETG |
| 1 | Wire gland | [`case/ir-ac-case-gland.stl`](case/ir-ac-case-gland.stl), in TPU 95A (optional; Blu-Tack works too) |
| 5 | M2 x 5 mm self-tapping screws | 3 for the PCB, 2 for the SHT40 |
| 4 | M2 x 12 mm self-tapping screws, socket or pan head | shell to base, from the front |
| 2 | ~3.5 mm countersunk screws and wall plugs | base to wall (or use foam tape) |
| 1 | 5 V USB power supply, 500 mA or more, and a USB-C cable | a slim or right-angle plug fits the bottom notch best |

### Tools

- Soldering iron with a fine tip, solder, and side cutters
- Multimeter (optional, but handy for checking the resistors and pin labels)
- 3D printer that can print PLA or PETG, plus TPU for the gland
- 2 mm hex key or a small screwdriver to suit your screws
- A computer with a USB-C data cable for the first flash
- Home Assistant with the ESPHome Device Builder app installed

## Step 1: Order the PCB

Order the boards first, because they take the longest to arrive. While you wait, you can print the case and even test the circuit on a breadboard.

![Render of the IR A/C v1 carrier board](pcb/ir-ac-pcb-preview.png)

*The IR A/C v1 carrier board (44 x 30 mm).*

**Easiest way:** order the board from its [PCBWay shared project page](https://www.pcbway.com/project/shareproject/W718895AS1F2_ir_ac_gerbers_d2eccb0d.html). The Gerbers and settings are already set up, so you only choose the quantity and solder mask colour.

To use another fab, such as JLCPCB, upload the Gerbers yourself:

1. Go to PCBWay or JLCPCB and choose an instant PCB quote.
2. Upload [`pcb/ir-ac-gerbers.zip`](pcb/ir-ac-gerbers.zip) without unzipping it. The site reads the size (44 x 30 mm) and layer count by itself.
3. Keep the default options:

| Option | Setting |
| --- | --- |
| Layers | 2 |
| Thickness | 1.6 mm |
| Surface finish | HASL (with lead or lead-free) |
| Solder mask colour | any |
| Quantity | 5 (the minimum) |
| Assembly / stencil | none |

4. Check the online preview against [`pcb/ir-ac-pcb-preview.png`](pcb/ir-ac-pcb-preview.png). You should see 3 mounting holes and the labels D1, D2, Q1, R1–R3, U2, J1 and J2.
5. Place the order. Boards usually arrive in 1–2 weeks.

## Step 2: Print the case

The case has 3 printed parts and needs no supports. Together they take about 3 hours and about 20 g of filament.

| Part | Material | Orientation on the bed |
| --- | --- | --- |
| Shell (front cover) | PLA, or PETG for a sunny wall | front face down, open back facing up |
| Base (wall plate) | PLA or PETG | flat, wall side down |
| Wire gland | TPU 95A | flat on its flange (the wide face) |

![The case shell from the front and inside, and the base plate](images/case-parts.png)

*The shell from the front and from inside, and the base plate with its posts and standoffs.*

### Settings for the shell and base

- 0.4 mm nozzle, 0.2 mm layers (0.16 mm for a smoother front face)
- 3 walls, so the screw posts print solid
- 4 top and 4 bottom layers, 20 % infill
- No supports. The vents print as short bridges.

### Settings for the gland

- 20–25 mm/s, with retraction low or off
- 100 % infill (it’s thin, so it’s nearly all walls anyway)

### Checks after printing

1. Clean any bridging sag out of the vents with a craft knife.
2. Test-fit the base inside the shell. It has 0.25 mm clearance per side. If it’s tight, sand the base edges.
3. The screw holes are 1.6 mm pilots for M2 self-tapping screws. Drive each screw in once and back it out, so it cuts a clean thread before final assembly.
4. Make sure the gland’s slit opens cleanly into its hole. If it fused shut, run a craft knife up it.

## Step 3: Solder the board

Solder the lowest parts first, so each part stays put when you turn the board over. Every part goes in from the side with the white labels.

1. **Resistors R1, R2, R3.** These can go either way round. Check each value with a multimeter, or read the colour bands. On 5-band resistors, 1 kΩ is brown-black-black-brown, 10 kΩ is brown-black-black-red, and 20 Ω is red-black-black-gold.

| Position | Value | Job |
| --- | --- | --- |
| R1 | 1 kΩ | between the ESP32 pin and the transistor base |
| R2 | 10 kΩ | holds the LEDs off while the ESP32 boots |
| R3 | 20–22 Ω | sets the LED current (about 100 mA in pulses) |

2. **Transistor Q1 (S8050).** Turn its flat face toward the word “flat” on the board. The legs are E, B, C, left to right.
3. **IR LEDs D1 and D2.** The long leg (anode) goes in the round pad, and the short leg on the flat side goes in the square pad marked K. Leave about 2 mm of leg above the board, so the domes reach the holes in the front of the case.
4. **IR receiver U2 (TSOP38238).** Turn the domed lens toward the word “lens”. After soldering, fold it over the board edge so the lens faces up, toward the front of the case.
5. **ESP32-C3 Super Mini (J1).** Mount it face up on its pin headers, with the USB-C socket hanging over the board edge. Before you solder, check that the 5V, GND and 3V3 labels on the module line up with the labels on the board. Solder one corner pin, check that the module sits flat, then do the rest.
6. **Sensor wires (J2).**
   1. Cut 4 thin wires about 6 cm long and solder them to J2: 3V3, GND, SCL and SDA.
   2. Slide a 4 cm piece of heat-shrink over all 4 wires now, before you solder the far ends.
   3. Solder the far ends to the SHT40 pads to match: 3V3 to VCC, GND to GND, SCL to SCL, and SDA to SDA. The order is reversed between the two boards, so the wires cross over. Follow the labels, not the positions.
   4. Shrink the tube over the middle of the wires.
7. **Inspect.** Look for solder bridges between neighbouring pins, especially on the ESP32 headers. Trim all the leads underneath to about 1 mm, so they clear the standoffs and the locator rails.

There are no pin headers or plugs for the sensor, because there’s no room for Dupont housings in the case.

## Step 4: Flash ESPHome and add it to Home Assistant

You can flash the ESP32-C3 before the other parts arrive. It comes online in Home Assistant straight away, and the sensor readings appear once the SHT40 is wired.

1. In Home Assistant, open the **ESPHome Device Builder** app and choose **New device**. Give it a name, such as “Study AC IR”, and pick **ESP32-C3**.
2. Copy the key that the Builder generates under `api: encryption: key:`. Keep it, and don’t share it.
3. Open the new device’s YAML and replace everything with one of the example configs in [`esphome/`](esphome/): [`study-ac-ir.yaml`](esphome/study-ac-ir.yaml) is set up for a Daikin, and [`bedroom-ac-ir.yaml`](esphome/bedroom-ac-ir.yaml) for a Fujitsu.
4. Edit 3 things:
   1. Set `device_name` and `friendly_name` at the top.
   2. Paste your key back in place of `PASTE_BUILDER_KEY_HERE`.
   3. Change the `climate:` platform to suit your A/C, for example `daikin`, `fujitsu_general`, `mitsubishi` or `toshiba`. The ESPHome docs list every IR climate platform and the remotes each one supports.
5. Plug the ESP32-C3 into your computer with a USB-C data cable. Click **Install**, choose **Plug into this computer**, and follow the prompts. Later updates go over Wi-Fi.
6. When it finishes, Home Assistant shows a new ESPHome device. Click **Configure** to add it, and assign it to a room.

The config already includes these settings:

- IR transmit on GPIO4 and receive on GPIO3
- the SHT40 on I2C (SDA GPIO5, SCL GPIO6)
- the blue onboard LED on GPIO8 as a status light
- Wi-Fi power set to 8.5 dB, because the Super Mini’s tiny antenna drops out at full power

If the first build fails with an error like `cc1: not found`, the compiler download was corrupted. In the Builder, use **Clean build files**, or delete the device and add it again.

## Step 5: Test before you close it up

Test the controller on the bench, while everything is still easy to reach. Power it from USB and open its **Logs** in the Device Builder.

- [ ] **Sensor:** the logs show the SHT40 found at 0x44, and Home Assistant shows a sensible temperature and humidity.
- [ ] **Receiver:** point the A/C remote at the TSOP and press a button. The logs should show a decoded frame, which confirms the receiver works and shows your remote’s protocol.
- [ ] **Transmitter:** stand within about 3 m of the A/C and change the mode or temperature from Home Assistant. The A/C should beep and respond.
- [ ] **LEDs:** if nothing happens, look at the IR LEDs through a phone camera while you send a command. Most phone cameras show IR as a faint purple flash.

Once everything works, change `dump: all` to `dump: []` in the YAML and install again. This stops the receiver from filling the logs.

## Step 6: Assemble and mount

Pick the spot first. The front of the case needs a clear line of sight to the A/C’s indoor unit, within about 5 m. For accurate readings, keep it out of direct sun, away from lamps and appliances, and about 1.2–1.5 m above the floor.

1. **Base to the wall.** Fix the base with 2 countersunk screws and wall plugs, or with foam tape. The USB notch goes at the bottom.
2. **Board.** Set the board on the 3 standoffs, with the LEDs and receiver toward the top. Fix it with 3 x M2 x 5 screws. Don’t overtighten them in plastic.
3. **Sensor.** Screw the SHT40 to its 2 standoffs in the lower chamber with 2 x M2 x 5 screws, with the chip facing out and the pads toward the board.
4. **Wire gland.** Push the heat-shrunk wire bundle up the gland’s slit into its hole. Then stand the gland between the 2 low rails on the base, with its flange on the sensor side. The gland stops warm air from the ESP32 reaching the sensor. If you don’t have one, press Blu-Tack around the wires once the shell is on.
5. **Power.** Plug the USB-C cable in, and route it out through the notch in the bottom.
6. **Shell.** Lower the shell straight down over everything. The shelf’s open notch slides over the gland and wires. Check that the LED domes and receiver line up with their front openings, then close it with 4 x M2 x 12 screws from the front.
7. **Final check.** Change a setting from Home Assistant, and make sure the A/C responds from the controller’s final position.

## Troubleshooting and tuning

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| Temperature reads 1–2 °C high | the ESP32 warms the case slightly | compare with a reference thermometer after an hour, then set `temp_offset` (for example `"-1.5"`) and reinstall |
| Sensor shows “unknown” | wiring or address | check the wires against the labels (SDA to SDA, SCL to SCL), and look for `0x44` in the boot log |
| A/C ignores commands | wrong protocol, or weak or blocked IR | confirm the remote decodes in the logs; try the other platforms for your brand; check the LEDs with a phone camera; move closer |
| Range is short | LED current too low | use 20–22 Ω for R3, and point the case at the unit |
| Receiver logs nothing | lens orientation or wiring | the lens must face the front window; check U2’s orientation against the “lens” label |
| Wi-Fi keeps dropping | the Super Mini’s small antenna | keep `output_power: 8.5dB`; move the controller or the access point |
| Swing options don’t match the unit | ESPHome shows every swing mode the protocol has | on a tile card, add the `climate-swing-modes` feature with only the modes your unit has |

If your remote isn’t supported by any ESPHome climate platform, Home Assistant has native “Infrared” integrations for some brands (such as Daikin and Fujitsu). Those can drive the controller’s IR transmitter instead.

### Project files

- [`pcb/`](pcb/): Gerbers, the KiCad board, a preview render and STEP models
- [`case/`](case/): STL and STEP files for the shell, base and gland, plus the CadQuery scripts that generate them
- [`esphome/`](esphome/): example configs
- [`parts/`](parts/): a STEP model of the SHT40 breakout
- [`BOM.md`](BOM.md) and [`bom.csv`](bom.csv): the full parts list
