#pragma once

// Copy this file to config.h and change the values for your station.
#define WIFI_SSID "FACTORY_WIFI_NAME"
#define WIFI_PASSWORD "FACTORY_WIFI_PASSWORD"

// IP address of the local inspection PC. The ESP32 and PC must share a LAN.
#define INSPECTION_SERVER "http://192.168.1.100:3000"

// Must match a saved calibration profile in the web interface.
#define INSPECTION_PROFILE_ID "HF-PART-001"
#define PART_ID_PREFIX "HF-ESP32"

// AI Thinker ESP32-CAM pins available when the microSD slot is not used.
// Confirm boot-strapping requirements for your exact board before wiring.
#define TRIGGER_INPUT_PIN 13
#define PASS_OUTPUT_PIN 14
#define FAIL_OUTPUT_PIN 15

// Input is active LOW. Outputs are active HIGH and are only logic signals.
#define OUTPUT_PULSE_MS 750
#define CAPTURE_COOLDOWN_MS 1200

