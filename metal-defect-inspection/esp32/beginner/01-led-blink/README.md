# Project 1 — Blink a light

This first project proves that your computer, USB-to-serial adapter, Arduino setup, ESP32 board, and upload procedure are working.

## What you need

- AI Thinker ESP32-CAM or a normal ESP32 DevKit
- Data-capable USB cable, or a 5 V USB-to-serial adapter for ESP32-CAM
- Arduino IDE 2.x
- No external LED is required when using the board's built-in light

## Select your board in the code

Open `led_blink.ino`.

For **AI Thinker ESP32-CAM**, keep:

```cpp
#define USE_ESP32_CAM 1
```

This uses the bright built-in flash LED on GPIO 4.

For a common **ESP32 DevKit**, change it to:

```cpp
#define USE_ESP32_CAM 0
```

This uses GPIO 2, which is the built-in LED on many DevKit boards. If your board uses another LED pin, change `LED_PIN` in the sketch.

## Install ESP32 support

1. Open Arduino IDE.
2. Open **File → Preferences**.
3. Add this Boards Manager URL:

   ```text
   https://espressif.github.io/arduino-esp32/package_esp32_index.json
   ```

4. Open **Tools → Board → Boards Manager**.
5. Search for `esp32` and install **esp32 by Espressif Systems**.

## AI Thinker ESP32-CAM upload wiring

| USB-to-serial adapter | ESP32-CAM |
|---|---|
| 5 V | 5 V |
| GND | GND |
| TX | U0R |
| RX | U0T |
| GND during upload | GPIO 0 |

Important:

- Use a stable 5 V supply. Weak power is a common cause of upload and camera problems.
- TX connects to RX/U0R and RX connects to TX/U0T.
- Connect GPIO 0 to GND only while uploading.

## Upload

1. Open `led_blink.ino` in Arduino IDE.
2. For ESP32-CAM, select **Tools → Board → ESP32 Arduino → AI Thinker ESP32-CAM**.
3. For a DevKit, select the exact board or **ESP32 Dev Module**.
4. Select the correct serial port.
5. Click **Upload**.
6. If the IDE shows `Connecting...`, press the ESP32 reset button once.
7. Wait for `Hard resetting via RTS pin...` or a successful upload message.

For ESP32-CAM after uploading:

1. Disconnect power.
2. Remove the GPIO 0-to-GND wire.
3. Reconnect power or press reset.

## Expected result

The built-in light should:

- turn on for one second;
- turn off for one second;
- repeat continuously.

Open **Tools → Serial Monitor**, set it to `115200 baud`, and you should see:

```text
ESP32 LED blink project started
LED pin: GPIO 4
LIGHT ON
LIGHT OFF
```

## Optional external LED for a DevKit

If the board has no built-in LED:

```text
GPIO 2 ---- 220–330 ohm resistor ---- LED anode (+)
GND -------------------------------- LED cathode (-)
```

Do not connect an LED directly without a current-limiting resistor.

## Troubleshooting

- **No serial port:** try another data-capable USB cable or install the adapter's USB driver.
- **Upload timeout:** connect GPIO 0 to GND, reset, and upload again.
- **Brownout message:** use a stronger, stable 5 V supply.
- **Upload succeeds but no blinking:** remove GPIO 0 from GND and reset.
- **DevKit LED does not blink:** confirm the board's built-in LED GPIO; it may not be GPIO 2.
- **ESP32-CAM light stays dim:** GPIO 4 is also associated with the microSD interface; do not use microSD for this first test.

Once the LED blinks correctly, the next project is a button-controlled light.

