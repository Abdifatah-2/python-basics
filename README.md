# Python Basics

A growing collection of beginner-friendly Python exercises and small web projects created while I learn software development.

## About me

Hi, I'm Fatebile — a first-year engineering student at Jilin University in Changchun, China.

I'm currently learning:

- Python fundamentals
- Problem-solving and algorithms
- HTML, CSS, and JavaScript
- Git and GitHub
- How to turn ideas into practical projects

## Run all 10 automotive demos

[Download Automotive Lab](automotive/AutomotiveLab.zip) · [Watch seven project upgrades](automotive/walkthrough.mp4) · [Explore technical reports](automotive/reports/README.md)

Extract the ZIP and open Results.html for the recorded results. Start-Windows.bat runs all ten sample analyses and opens the interactive dashboard with Python 3.12. All demos use synthetic inputs.

## DriveGuard

[Open the project](driveguard/README.md) · [Download the app](driveguard/DriveGuard.zip) · [Watch the demo](driveguard/demo.mp4) · [Read the timing study](driveguard/REPORT.md)

Explore eye opening, mouth movement and head offset with a local webcam or a synthetic replay. Stationary research use only.

## TruckPilot

[Open the project](truckpilot/README.md) · [Download offline app](truckpilot/TruckPilot.zip) · [Watch demo](truckpilot/demo.mp4)

Track state mileage and fuel purchases, export quarterly records and compare load offers with unpaid pickup miles included.

## MetalGuard workbench

[IR-triggered inspection](MetalGuard-workbench/) · [Download the kit](MetalGuard-workbench/MetalGuard.zip) · [Illustrated setup guide](MetalGuard-workbench/MetalGuard-Guide.pdf)

## MetalGuard 2.0

[Two-board setup](MetalGuard2/SETUP.md) · [Real-image evaluation](MetalGuard2/REPORT.md) · [Source and tests](MetalGuard2/README.md)

Explore an ESP32-CAM and WROOM bench prototype with manual review, plus a separate comparison on real metal-nut photos.

## MetalGuard inspection study

[Open the study](metalguard-study/README.md) · [Watch the demo](metalguard-study/demo.mp4) · [Read the experimental results](metalguard-study/REPORT.md)

Compare two defect detectors on 240 simulated test images and investigate the pit both methods missed.

## Automotive Lab

[Explore ten automotive projects with a shared Python dashboard](automotive/README.md) · [Preview the dashboard](automotive/dashboard.jpg)

Try visual inspection, truck expense analysis, fleet efficiency, battery capacity estimation and manual search with synthetic examples or your own inputs.

## First hardware project: ESP32 LED blink

My first ESP32 project uses Arduino IDE to blink an external LED on a breadboard.

- [Start here: parts, breadboard wiring, and upload instructions](esp32/01-led-blink/README.md)
- [Open the Arduino blink sketch](esp32/01-led-blink/led_blink/led_blink.ino)

Use a normal classic ESP32 DevKit, one LED, and a **220 Ω resistor**. Power the board through USB. The sketch is Arduino C++; hardware testing is still pending.

Next hardware lessons are planned: button control, traffic lights, Wi-Fi control, and sensors.

## Planned projects

- **Hello World** — a first Python program
- **Command-line calculator** — practice with input, functions, and conditionals
- **Beginner exercises** — small programs covering core Python concepts
- **Fatebile Store** — a simple website built with HTML, CSS, and JavaScript

## Learning goals

- Write clear, readable code
- Build projects from start to finish
- Document what I learn
- Improve through regular practice
- Share progress publicly

## Technologies

- Python 3
- HTML
- CSS
- JavaScript
- Git and GitHub

## Follow my progress

More exercises, project files, and write-ups are coming soon.

You can find me on GitHub at [@Abdifatah-2](https://github.com/Abdifatah-2).

## Metal-part defect inspection prototype

[Open the project and setup guide](metal-defect-inspection/README.md).

A Python web and command-line app that compares part images against a known-good reference, highlights suspected defects, saves inspection results in SQLite, and supports part profiles and calibration. Includes generated demo images, six automated tests, and optional ESP32-CAM capture firmware. A normal ESP32 DevKit has no built-in camera; start on the PC with demo images.

This is a learning prototype intended for exploring quality inspection at Hongqi Fangrong, not a validated plant installation. Real-part validation and quality-team approval are required before production decisions.
