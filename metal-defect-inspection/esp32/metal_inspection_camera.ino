#include "esp_camera.h"
#include <HTTPClient.h>
#include <WiFi.h>

#include "config.h"

// AI Thinker ESP32-CAM camera pins.
#define PWDN_GPIO_NUM 32
#define RESET_GPIO_NUM -1
#define XCLK_GPIO_NUM 0
#define SIOD_GPIO_NUM 26
#define SIOC_GPIO_NUM 27
#define Y9_GPIO_NUM 35
#define Y8_GPIO_NUM 34
#define Y7_GPIO_NUM 39
#define Y6_GPIO_NUM 36
#define Y5_GPIO_NUM 21
#define Y4_GPIO_NUM 19
#define Y3_GPIO_NUM 18
#define Y2_GPIO_NUM 5
#define VSYNC_GPIO_NUM 25
#define HREF_GPIO_NUM 23
#define PCLK_GPIO_NUM 22

unsigned long lastCaptureMs = 0;
bool previousTrigger = HIGH;

void setOutputs(bool pass, bool fail) {
  digitalWrite(PASS_OUTPUT_PIN, pass ? HIGH : LOW);
  digitalWrite(FAIL_OUTPUT_PIN, fail ? HIGH : LOW);
}

void pulseResult(bool pass) {
  setOutputs(pass, !pass);
  delay(OUTPUT_PULSE_MS);
  setOutputs(false, false);
}

void connectWiFi() {
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.print("Connecting to Wi-Fi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print('.');
  }
  Serial.println();
  Serial.print("ESP32 IP: ");
  Serial.println(WiFi.localIP());
}

bool initializeCamera() {
  camera_config_t config;
  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer = LEDC_TIMER_0;
  config.pin_d0 = Y2_GPIO_NUM;
  config.pin_d1 = Y3_GPIO_NUM;
  config.pin_d2 = Y4_GPIO_NUM;
  config.pin_d3 = Y5_GPIO_NUM;
  config.pin_d4 = Y6_GPIO_NUM;
  config.pin_d5 = Y7_GPIO_NUM;
  config.pin_d6 = Y8_GPIO_NUM;
  config.pin_d7 = Y9_GPIO_NUM;
  config.pin_xclk = XCLK_GPIO_NUM;
  config.pin_pclk = PCLK_GPIO_NUM;
  config.pin_vsync = VSYNC_GPIO_NUM;
  config.pin_href = HREF_GPIO_NUM;
  config.pin_sccb_sda = SIOD_GPIO_NUM;
  config.pin_sccb_scl = SIOC_GPIO_NUM;
  config.pin_pwdn = PWDN_GPIO_NUM;
  config.pin_reset = RESET_GPIO_NUM;
  config.xclk_freq_hz = 20000000;
  config.pixel_format = PIXFORMAT_JPEG;
  config.grab_mode = CAMERA_GRAB_LATEST;
  config.fb_location = CAMERA_FB_IN_PSRAM;

  if (psramFound()) {
    config.frame_size = FRAMESIZE_UXGA;
    config.jpeg_quality = 10;
    config.fb_count = 2;
  } else {
    config.frame_size = FRAMESIZE_SVGA;
    config.jpeg_quality = 12;
    config.fb_count = 1;
    config.fb_location = CAMERA_FB_IN_DRAM;
  }

  esp_err_t error = esp_camera_init(&config);
  if (error != ESP_OK) {
    Serial.printf("Camera initialization failed: 0x%x\n", error);
    return false;
  }
  return true;
}

String buildInspectionUrl() {
  String partId = String(PART_ID_PREFIX) + "-" + String(millis());
  String url = String(INSPECTION_SERVER) + "/api/inspect/raw";
  url += "?profile_id=" + String(INSPECTION_PROFILE_ID);
  url += "&part_id=" + partId;
  url += "&operator=ESP32-CAM";
  return url;
}

void captureAndInspect() {
  if (WiFi.status() != WL_CONNECTED) {
    connectWiFi();
  }

  // Discard one frame so automatic exposure settles on the current part.
  camera_fb_t *warmup = esp_camera_fb_get();
  if (warmup != nullptr) {
    esp_camera_fb_return(warmup);
  }
  delay(80);

  camera_fb_t *frame = esp_camera_fb_get();
  if (frame == nullptr) {
    Serial.println("Camera capture failed");
    pulseResult(false);
    return;
  }

  HTTPClient http;
  http.setTimeout(15000);
  http.begin(buildInspectionUrl());
  http.addHeader("Content-Type", "image/jpeg");
  int status = http.POST(frame->buf, frame->len);
  String response = status > 0 ? http.getString() : "";
  esp_camera_fb_return(frame);
  http.end();

  if (status != 200) {
    Serial.printf("Inspection request failed. HTTP %d: %s\n", status, response.c_str());
    pulseResult(false);
    return;
  }

  bool passed = response.indexOf("\"verdict\": \"PASS\"") >= 0;
  bool failed = response.indexOf("\"verdict\": \"FAIL\"") >= 0;
  if (!passed && !failed) {
    Serial.printf("Unexpected response: %s\n", response.c_str());
    pulseResult(false);
    return;
  }

  Serial.printf("Inspection result: %s\n", passed ? "PASS" : "FAIL");
  pulseResult(passed);
}

void setup() {
  Serial.begin(115200);
  pinMode(TRIGGER_INPUT_PIN, INPUT_PULLUP);
  pinMode(PASS_OUTPUT_PIN, OUTPUT);
  pinMode(FAIL_OUTPUT_PIN, OUTPUT);
  setOutputs(false, false);
  connectWiFi();
  if (!initializeCamera()) {
    while (true) {
      setOutputs(false, true);
      delay(250);
      setOutputs(false, false);
      delay(750);
    }
  }
  Serial.println("Inspection controller ready");
}

void loop() {
  bool trigger = digitalRead(TRIGGER_INPUT_PIN);
  bool fallingEdge = previousTrigger == HIGH && trigger == LOW;
  previousTrigger = trigger;
  if (fallingEdge && millis() - lastCaptureMs >= CAPTURE_COOLDOWN_MS) {
    lastCaptureMs = millis();
    captureAndInspect();
  }
  delay(10);
}

