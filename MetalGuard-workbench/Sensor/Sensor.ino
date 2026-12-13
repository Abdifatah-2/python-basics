// ESP32-WROOM development board only. Digital 3.3 V IR sensor.
constexpr int IR_PIN = 27;
constexpr int DETECTED = LOW;  // Change to HIGH if clear and present are reversed.
int candidate = -1, stable = -1;
unsigned long since = 0;
bool armed = false;
void setup() {
  Serial.begin(115200);
  pinMode(IR_PIN, INPUT);
  Serial.println("Remove part to arm");
}
void loop() {
  int value = digitalRead(IR_PIN);
  if (value != candidate) {
    candidate = value;
    since = millis();
  }
  if (candidate != stable && millis() - since >= 150) {
    stable = candidate;
    if (stable != DETECTED) {
      armed = true;
      Serial.println("CLEAR");
    } else if (armed) {
      armed = false;
      Serial.println("PART");
    } else {
      Serial.println("Blocked at startup - remove part");
    }
  }
  delay(5);
}
