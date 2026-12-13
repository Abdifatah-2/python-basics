# MetalGuard workbench

An IR sensor detects a part, an ESP32-CAM photographs it, and a Windows laptop compares the center of the image with a reference photo.

[Download the Windows kit](MetalGuard.zip) · [Build guide](MetalGuard-Guide.pdf) · [Wiring](MetalGuard-Wiring.png) · [Illustrated steps](Pictures/) · [Software and drivers](Links.txt)

![WROOM and IR module wiring](MetalGuard-IR.png)

## First inspection

1. Follow the guide to wire the sensor and upload [Sensor.ino](Sensor/Sensor.ino) to the WROOM and [Camera.ino](Camera/Camera.ino) to the AI Thinker ESP32-CAM.
2. While online, run `Install.bat`. Connect the laptop to MetalGuard-CAM using the password shown in the camera serial monitor at 115200 baud. It changes after a reset.
3. Run `Run.bat` and choose **R** to save a centered good part. Run it again with **T** for one comparison or **A** to trigger captures over the WROOM serial port.
4. Review the saved images in `photos/` and scores in `inspection.csv`. Keep lighting and part placement fixed.

The score is the mean absolute grayscale difference over the center crop. The example threshold of 12 needs calibration. A similar image does not establish that a part is defect-free.
