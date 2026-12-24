# fujitsu_jw

ESPHome `climate_ir` platform for Fujitsu split systems with AR-JW / AR-DB style remotes (tested
against an AR-JW17 on an AST12LMACW). These remotes send a 15-byte state frame with message type
0xFC. ESPHome's built-in `fujitsu_general` sends the 16-byte AR-RAH2E frame (type 0xFE), which these
units ignore.

It is a copy of ESPHome 2026.12's `fujitsu_general` with three changes: 15-byte state frame, type
byte 0xFC, length byte 0x08, and the checksum covers bytes 7 to 13. The off command is sent as 6
bytes with no checksum byte, as the AR-JW17 sends it (fujitsu_general adds a 7th checksum byte,
which these units ignore). Mode, fan and temperature fields are unchanged.

Swing: these remotes have vertical louvres only, and the state frame carries no swing. Swing is
switched with a separate toggle command (0x6D), so the climate offers Off and Vertical and sends the
toggle when the swing changes. The optional `step_vertical` button sends the louvre step ("jog")
command, 0x6C.

```yaml
external_components:
  - source: github://SeanMH22/esp32-ir-ac-controller@main
    components: [fujitsu_jw]

climate:
  - platform: fujitsu_jw
    transmitter_id: ir_tx
    receiver_id: ir_rx
    sensor: room_temp

button:
  - platform: fujitsu_jw
    fujitsu_jw_id: bedroom_ac
    step_vertical:
      name: Louvre step
```

## Licence

This folder is derived from ESPHome's `fujitsu_general` component. ESPHome licenses its C++ code
under GPLv3 and its Python code under MIT, so `fujitsu_jw.cpp` and `fujitsu_jw.h` stay under
GPLv3 (https://www.gnu.org/licenses/gpl-3.0.html) and `__init__.py` / `climate.py` under MIT.
The rest of this repository is MIT (see the top-level LICENSE).
