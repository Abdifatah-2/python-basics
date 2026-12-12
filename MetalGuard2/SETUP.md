# Windows bench setup

## 1. Identify the boards

The controller is a classic ESP32-WROOM development board with USB and exposed GPIO25 and GPIO26. The camera must support Espressif's CameraWebServer example. Instructions below assume an AI Thinker ESP32-CAM on a compatible USB programmer base. Confirm the label before selecting a camera model. If the camera is bare, use its matching programmer base or follow the manufacturer's programming guide. The WROOM alone does not capture pictures.

The camera and PC share a private Wi-Fi network. The WROOM connects to the PC by USB data cable. **No jumper wires run between the two boards.** Each uses its own supported USB power path. Never join their power pins. No external actuator or factory equipment is needed.

## 2. Set up the WROOM indicators

Disconnect power before wiring. Use one 330 Ω resistor per LED. On a board with male header pins and no breadboard, female-to-female jumpers can connect header pins to component leads. Use insulated, secure joints or a terminal strip for resistor-to-LED connections. Use separate GND pins or a common ground terminal. Avoid loose bare leads.

| WROOM printed pin | Series connection | Meaning |
|---|---|---|
| GPIO25 or IO25 | 330 Ω resistor → amber LED long leg → short leg to GND | Always requires review |
| GPIO26 or IO26 | 330 Ω resistor → red LED long leg → short leg to GND | Extra flag for five seconds |

Use GPIO labels, not physical pin counts. Do not connect LEDs directly to 3V3 or 5V. A dark board or an unconfirmed acknowledgment is a fault, never a pass.

1. Install the Espressif ESP32 board package in Arduino IDE. Connect only the WROOM with a USB data cable. Look in Windows Device Manager under Ports for the COM number, usually a CP210x entry on this board.
2. Open indicator/indicator.ino. Choose the correct board variant, typically ESP32 Dev Module for a generic classic WROOM DevKit, then its COM port. Upload and close Serial Monitor.
3. Complete the [Python installation](README.md). Replace COM5 below with your actual WROOM port.

```powershell
.\.venv\Scripts\python.exe -m serial.tools.list_ports -v
.\.venv\Scripts\python.exe station.py --port COM5 --lights
```

Expected sequence is amber, amber plus red, then amber. Confirm the physical LEDs as well as the three acknowledgments. If the port vanishes, check the USB data cable and CP210x driver. Only one program can hold the serial port at a time.

## 3. Set up the camera

1. Seat the camera on its compatible programmer base in the orientation specified by its manufacturer. Plug it into a second USB port. Select the camera's port and matching board in Arduino IDE.
2. Open File → Examples → ESP32 → Camera → CameraWebServer. In board_config.h enable only the model that matches your board. For AI Thinker this is `CAMERA_MODEL_AI_THINKER`. Older example layouts may place the selection in the main sketch. Keep only one model enabled.
3. Enter your own 2.4 GHz Wi-Fi credentials in your local sketch. Never publish them. Upload the example. Open Serial Monitor at 115200 baud and reset the camera. Copy the printed IPv4 address.
4. On the same private network, open the camera page and try its /capture address, for example `http://192.168.1.42/capture`. Confirm that you see a fresh JPEG. Close any running stream. If campus Wi-Fi isolates devices, use a private router or hotspot that allows local clients. This example uses plain HTTP without authentication. Never expose it to the internet or a plant network.

[Espressif example source](https://github.com/espressif/arduino-esp32/tree/master/libraries/ESP32/examples/Camera/CameraWebServer)

## 4. Calibrate with your own parts

Fix the camera above a matte dark background. Use diffuse light and center the nut in the square center crop. Check sharpness and keep the part within the crop. Do not mix geometries. Use multiple verified clean parts and small realistic variations. Do not use any of the later evaluation parts. Start in a fresh project folder for each new camera, part or lighting setup.

```powershell
.\.venv\Scripts\python.exe station.py --ip 192.168.1.42 --collect
```

Press Enter after positioning each clean part. Collect at least 10 distinct usable images, preferably 30 or more. Type q then Enter to stop. Inspect local/good manually and move any bad reference out of that folder. Calibration frames remain on your PC.

## 5. Inspect and verify

```powershell
.\.venv\Scripts\python.exe station.py --ip 192.168.1.42 --port COM5 --save
```

Press Enter once per part. Remove --save to omit inspection images. The log in local/inspections.csv records UTC time, event ID, action, score and indicator acknowledgment. An empty score means capture or quality failure. A FLAG adds a temporary red light. REVIEW stays amber even for low scores. Type q to quit. Acknowledgment only confirms firmware receipt. Check the actual lights separately.

After calibration, test a saved file without either board using `station.py --file sample.jpg` with the same Python executable. For a bench acceptance check, verify the lights, inspect a known-good part and a marked sample, then disconnect camera power before another capture. Confirm the log records REVIEW with no score. Stop if communications fail. Record real results separately from replay logs.
