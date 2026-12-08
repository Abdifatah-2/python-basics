#include <Arduino.h>

constexpr int RED_LED = 25;
constexpr int YELLOW_LED = 26;
constexpr int GREEN_LED = 27;

void showLight(int pin, unsigned long durationMs) {
  digitalWrite(pin, HIGH);
  delay(durationMs);
  digitalWrite(pin, LOW);
}

void setup() {
  pinMode(RED_LED, OUTPUT);
  pinMode(YELLOW_LED, OUTPUT);
  pinMode(GREEN_LED, OUTPUT);
  digitalWrite(RED_LED, LOW);
  digitalWrite(YELLOW_LED, LOW);
  digitalWrite(GREEN_LED, LOW);
}

void loop() {
  showLight(RED_LED, 5000);
  showLight(GREEN_LED, 5000);
  showLight(YELLOW_LED, 2000);
}
