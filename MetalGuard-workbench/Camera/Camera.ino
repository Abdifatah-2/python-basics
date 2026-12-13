// AI Thinker ESP32-CAM with OV2640. Arduino-ESP32 3.x
#include <WiFi.h>
#include <WebServer.h>
#include "esp_camera.h"
#include "esp_random.h"
WebServer server(80);
char key[17];
void capture() {
  // Discard the buffered frame so the next exposure shows the new part.
  camera_fb_t *frame = esp_camera_fb_get();
  if (frame) esp_camera_fb_return(frame);
  frame = esp_camera_fb_get();
  if (!frame) {
    server.send(503, "text/plain", "Camera capture failed");
    return;
  }
  server.sendHeader("Cache-Control", "no-store");
  server.setContentLength(frame->len);
  server.send(200, "image/jpeg", "");
  auto client = server.client();
  client.write(frame->buf, frame->len);
  esp_camera_fb_return(frame);
}
void setup() {
  Serial.begin(115200);
  delay(800);
  camera_config_t c = {};
  c.ledc_channel = LEDC_CHANNEL_0;
  c.ledc_timer = LEDC_TIMER_0;
  c.pin_pwdn = 32; c.pin_reset = -1; c.pin_xclk = 0;
  c.pin_sccb_sda = 26; c.pin_sccb_scl = 27;
  c.pin_d0 = 5; c.pin_d1 = 18; c.pin_d2 = 19; c.pin_d3 = 21;
  c.pin_d4 = 36; c.pin_d5 = 39; c.pin_d6 = 34; c.pin_d7 = 35;
  c.pin_vsync = 25; c.pin_href = 23; c.pin_pclk = 22;
  c.xclk_freq_hz = 20000000;
  c.pixel_format = PIXFORMAT_JPEG;
  c.frame_size = psramFound() ? FRAMESIZE_VGA : FRAMESIZE_QVGA;
  c.fb_location = psramFound() ? CAMERA_FB_IN_PSRAM : CAMERA_FB_IN_DRAM;
  c.jpeg_quality = 12; c.fb_count = 1;
  esp_err_t err = esp_camera_init(&c);
  if (err != ESP_OK) {
    Serial.printf("Camera init failed 0x%x\n", (unsigned)err);
    while (true) delay(1000);
  }
  WiFi.mode(WIFI_AP);
  snprintf(key, sizeof(key), "%08lx%08lx", (unsigned long)esp_random(), (unsigned long)esp_random());
  if (!WiFi.softAP("MetalGuard-CAM", key)) {
    Serial.println("AP failed");
    while (true) delay(1000);
  }
  Serial.printf("Wi-Fi: MetalGuard-CAM\nPassword: %s\n", key);
  Serial.print("http://"); Serial.print(WiFi.softAPIP()); Serial.println("/capture");
  server.on("/capture", HTTP_GET, capture);
  server.begin();
}
void loop() { server.handleClient(); delay(2); }
