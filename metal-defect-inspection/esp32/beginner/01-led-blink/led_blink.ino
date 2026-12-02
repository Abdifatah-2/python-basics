// ESP32 Project 1: Blink a light
//
// Set USE_ESP32_CAM to 1 for an AI Thinker ESP32-CAM (built-in flash on GPIO 4).
// Set it to 0 for a common ESP32 DevKit (built-in LED is usually GPIO 2).

#define USE_ESP32_CAM 1

#if USE_ESP32_CAM
const int LED_PIN = 4;
#else
const int LED_PIN = 2;
#endif

const unsigned long ON_TIME_MS = 1000;
const unsigned long OFF_TIME_MS = 1000;

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);

  Serial.println();
  Serial.println("ESP32 LED blink project started");
  Serial.print("LED pin: GPIO ");
  Serial.println(LED_PIN);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  Serial.println("LIGHT ON");
  delay(ON_TIME_MS);

  digitalWrite(LED_PIN, LOW);
  Serial.println("LIGHT OFF");
  delay(OFF_TIME_MS);
}

