// Project 1: Blink an external LED on a classic ESP32 DevKit.
// GPIO 2 -> 220 ohm resistor -> LED anode (+).
// LED cathode (-) -> GND. Power the board through USB.
const int LED_PIN = 2;

void setup() {
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  delay(1000);
  digitalWrite(LED_PIN, LOW);
  delay(1000);
}
