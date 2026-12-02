# Project 1: Blink an LED with ESP32

Build your first circuit using a normal classic ESP32-WROOM DevKit and Arduino IDE. This sketch is Arduino C++, not Python.

## Parts

- ESP32 DevKit and a USB data cable
- Solderless breadboard
- One LED
- One 220 ohm resistor (220 Ω; a four-band version is red, red, brown, gold)
- Jumper wires

**220 Ω is resistance, not 220 volts. Use USB power only. Never connect mains electricity to this circuit. Unplug USB before wiring.**

## Keep the ESP32 on the breadboard

You can leave the ESP32 seated across the breadboard's central gap, with one row of pins on each side.

Each horizontal group of five holes is internally connected. The central gap separates the two groups. Different numbered rows are not connected. The long power rails are separate; this lesson does not use them.

Insert a jumper into an available hole in the same five-hole group as the ESP32 pin you need. Use the printed **GPIO 2 / IO2 / 2** and **GND** labels, not a counted pin position. Board layouts vary.

If your board covers every available hole beside its pins, place it beside the breadboard and use female-to-male jumpers.

## Wiring

```text
ESP32 GPIO 2 ---- 220 Ω resistor ---- LED long leg (+, anode)
ESP32 GND -------------------------- LED short leg (-, cathode)
```

The LED's flat edge usually marks its cathode. The resistor can face either direction.

Choose three unused five-hole groups beyond the ESP32. For example, on the a–e side of a standard breadboard, if these rows are free:

| Part | Breadboard holes |
| --- | --- |
| LED long leg | c10 |
| LED short leg | d11 |
| Resistor | b10 to b15 |
| Jumper from ESP32 GPIO 2 | a15 |
| Jumper from ESP32 GND | a11 |

Thus row 15 joins GPIO 2 to the resistor, row 10 joins the resistor to the LED anode, and row 11 joins the LED cathode to GND. The LED legs must be in different rows. Shift all three rows together if the board occupies this area.

## Arduino IDE setup and upload

1. Open Arduino IDE and its Boards Manager.
2. Search for **esp32** and install **esp32 by Espressif Systems**. If it is unavailable, add this URL in Preferences under Additional Boards Manager URLs:
   https://espressif.github.io/arduino-esp32/package_esp32_index.json
3. Download this repository using **Code → Download ZIP**, then extract it.
4. Open [led_blink/led_blink.ino](led_blink/led_blink.ino). Keep the sketch in the folder named `led_blink` so Arduino IDE's folder and sketch names match.
5. Connect your board with a USB data cable.
6. Select your exact board under **Tools → Board**. For a common classic ESP32-WROOM DevKit, **ESP32 Dev Module** is appropriate. ESP32-C3 and ESP32-S3 boards need their own board selection and confirmed LED GPIO.
7. Select its port under **Tools → Port**.
8. Click **Verify**, then **Upload**.
9. If uploading remains at `Connecting...`, hold **BOOT** until writing starts, then release it.

## Expected result

The external LED turns on for one second, off for one second, and repeats.

Change both `delay(1000)` values to `delay(500)` for a faster blink, then upload again. Delay values are milliseconds.

## Troubleshooting

- **No port:** try a known USB data cable and another USB port. If needed, install the driver matching your board's USB-to-serial chip.
- **Upload fails:** check the board and port selection; try the BOOT procedure above.
- **Upload succeeds but no light:** unplug USB and check LED polarity, GPIO label, resistor connections, and breadboard row groups.
- **Board's built-in LED behaves differently:** this lesson uses an external LED on GPIO 2; built-in LED pins vary between boards.
- **Board becomes hot:** unplug USB and check for a short circuit before reconnecting.

## Validation and next lessons

The sketch still requires compilation in Arduino IDE and testing on your physical board. Hardware operation is not yet verified.

Planned progression after this LED works: button-controlled LED, traffic lights, Wi-Fi LED control, sensor input, then camera-based metal-part inspection with suitable camera hardware.
