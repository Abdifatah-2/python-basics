# ESP32 Traffic Light

Build a tabletop traffic light with an ESP32 DevKit and three LEDs. The sketch cycles through red for five seconds, green for five seconds, and yellow for two seconds.

## Wiring

Use a breadboard, jumper wires, one red LED, one yellow LED, one green LED, and three 330 Ω resistors.

| LED | ESP32 output |
| --- | --- |
| Red | GPIO 25 |
| Yellow | GPIO 26 |
| Green | GPIO 27 |

For each LED, connect its GPIO to one end of a resistor. Connect the other end to the LED's anode (long leg). Connect the cathode (short leg) to the ESP32's GND. These pin numbers are for a classic ESP32 DevKit.

## Run the sketch

Open [traffic_light.ino](traffic_light/traffic_light.ino) in Arduino IDE. Select your ESP32 board and serial port, then upload. Adjust the durations in `loop()` to change the timing.
