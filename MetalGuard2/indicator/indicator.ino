// ESP32-WROOM DevKit. All outputs are advisory. No machine-control outputs.
const int amber = 25, red = 26;
unsigned long lastMessage = 0;
String line;
bool overflowed = false;

void indicate(bool flagged) {
  digitalWrite(amber, HIGH); // human review stays on for every result
  digitalWrite(red, flagged ? HIGH : LOW);
}

void setup() {
  pinMode(amber, OUTPUT);
  pinMode(red, OUTPUT);
  indicate(false);
  Serial.begin(115200);
}

void loop() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n') {
      int split = line.indexOf(' ');
      String id = line.substring(0, split);
      String cmd = line.substring(split + 1);
      bool valid = !overflowed && split == 8 && (cmd == "FLAG" || cmd == "REVIEW");
      for (int i = 0; i < id.length(); i++) valid &= isHexadecimalDigit(id[i]);
      indicate(valid && cmd == "FLAG");
      if (valid) {
        lastMessage = millis();
        Serial.println("ACK " + line);
      } else {
        Serial.println("ERR");
      }
      line = "";
      overflowed = false;
    } else if (c != '\r') {
      if (line.length() < 32) line += c;
      else overflowed = true;
    }
  }
  if (millis() - lastMessage > 5000) indicate(false);
}
