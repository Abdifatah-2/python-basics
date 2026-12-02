# ESP32-CAM station controller

New to ESP32? Complete the staged lessons in [`beginner/README.md`](beginner/README.md), starting with the LED blink project, before flashing the inspection controller.

The ESP32 captures a JPEG when the trigger input goes LOW, sends it to the local inspection PC, receives `PASS` or `FAIL`, and pulses the corresponding output.

## Architecture

```text
Part sensor / push button
          |
          v
     ESP32-CAM  -- JPEG over factory LAN -->  Inspection PC
          ^                                     |
          |------------ PASS/FAIL JSON ----------|
          |
          +--> optocoupler/relay --> PLC, stack light, or reject mechanism
```

The ESP32 does not run the main vision algorithm. A PC, industrial computer, or capable edge computer runs the Python inspection service.

## Arduino setup

1. Install Arduino IDE 2.x.
2. In Boards Manager, install **esp32 by Espressif Systems**.
3. Create an Arduino sketch folder named `metal_inspection_camera`, copy `metal_inspection_camera.ino` into it, and open the sketch.
4. Copy `config.example.h` to `config.h` in that sketch folder. Keep `config.h` private; it contains your Wi-Fi credentials.
5. Edit Wi-Fi, inspection-server IP, calibration profile, and I/O pins.
6. Select **AI Thinker ESP32-CAM** and enable PSRAM.
7. Compile and upload.

The sketch uses only libraries supplied with the Espressif Arduino core.

## Start the inspection PC

```bash
cd metal-defect-inspection
python3 -m pip install -r requirements.txt
python3 -m app.server --host 0.0.0.0 --port 3000
```

Open the web interface from a computer on the same LAN, calibrate the part, and save a profile whose ID matches `INSPECTION_PROFILE_ID`.

Set `INSPECTION_SERVER` to the inspection PC's fixed LAN IP, not `127.0.0.1`. Test connectivity with the PC firewall enabled only for the factory LAN.

## Typical ESP32-CAM upload wiring

| USB-to-serial adapter | ESP32-CAM |
|---|---|
| 5 V | 5 V |
| GND | GND |
| TX | U0R |
| RX | U0T |
| GND during upload | GPIO 0 |

After uploading, disconnect GPIO 0 from GND and reset the board.

Use a USB-to-serial adapter with 3.3 V UART logic even when supplying 5 V to the board's 5 V power pin. Never apply 5 V logic to RX or other GPIO pins.

## Industrial electrical safety

- ESP32 GPIO is 3.3 V logic and must not connect directly to 24 V PLC inputs, solenoids, contactors, or stack lights.
- Use an optocoupler, transistor driver, protected relay module, or approved industrial I/O interface.
- Add common-ground, isolation, fusing, flyback suppression, and emergency-stop behavior according to the plant electrical standard.
- Treat communication loss, HTTP errors, malformed replies, and camera failure as FAIL/manual-review states.
- Verify pin assignments and boot-strapping requirements for the exact ESP32-CAM board. The defaults assume an AI Thinker board without microSD use.

## API used by the ESP32

```http
POST /api/inspect/raw?profile_id=HF-PART-001&part_id=SERIAL-123&operator=ESP32-CAM
Content-Type: image/jpeg

<raw JPEG bytes>
```

Example response:

```json
{
  "verdict": "PASS",
  "defect_ratio": 0.00012,
  "inspection_id": 42,
  "profile_id": "HF-PART-001"
}
```

