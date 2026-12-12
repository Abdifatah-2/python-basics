# DriveGuard • Facial signal monitor

A stationary computer vision experiment for studying sustained changes in eye opening, mouth opening and head position. A quick blink and an extended closure should produce different results. A lost face should interrupt an observation. DriveGuard makes those decisions visible and exports their timing.

[Download the Windows-ready ZIP](DriveGuard.zip) · [Watch the walkthrough](demo.mp4) · [Read the experiment](REPORT.md)

![DriveGuard showing the simulated head offset event and its timing](preview.jpg)

**Use at a desk only. Never use while driving.** This independent prototype cannot determine alertness, fatigue, distraction or fitness to drive. No vehicle controls are connected.

## Run on Windows

1. Download DriveGuard.zip using GitHub's raw download button. Extract all files into one folder.
2. For the camera-free demo, double-click index.html and choose **Run demo**. The simulated signals last 15 seconds. Choose **Export CSV** to save event labels and times.
3. For the webcam, install Python 3 with the Python launcher. Double-click Start-Windows.bat. If the launcher is unavailable, open PowerShell in the extracted folder and run `python start.py`. On macOS or Linux use `python3 start.py`. No Python packages are needed for the app.
4. In the browser window choose **Start camera** and allow camera access. Center one face in even light. Look forward with eyes open and mouth relaxed for 20 valid frames. Try briefly opening your mouth and observe the trace. Use **Sound** for an optional tone.
5. Press **Stop** and export before starting another run. Close the terminal or press Ctrl+C to stop the local server.

Keep the vendor folder with the app. It includes local inference files. The launcher serves only on the computer's loopback interface. The app does not upload frames or persist video. The latest 40 events appear in the table. The CSV includes all triggered events from the current session. Treat exported logs as private. Use your own webcam or a consenting participant.

If the camera is unavailable, close other camera apps, check browser permissions and use the local launcher. A slow sampling warning means a gap exceeded 0.5 seconds and timers were reset. Close other programs and try a browser with hardware acceleration. Switching away from the tab stops the session.

## System architecture

```mermaid
flowchart TD
  A[Local webcam] --> B[Tiny Face Detector]
  B --> C{One usable face?}
  C -->|Yes| D[68 facial landmarks]
  C -->|No| E[Clear active timers]
  D --> F[Geometric ratios]
  F --> G[Median calibration]
  G --> H[Duration rules]
  I[Simulated signal replay] --> H
  E --> H
  H --> J[Signal plots and optional tone]
  H --> K[Session event CSV]
```

## Source and verification

- [Signal mathematics and timers](signals.js) and [browser camera controller](app.js)
- [Local Python launcher](start.py), [interface](index.html) and [styles](style.css)
- [Automated tests](test.js), [sampling experiment](experiment.js) and [recorded measurements](results.csv)

Use Node.js 20+ for `node --test test.js` and `node experiment.js`. For optional browser checks install Playwright with `python -m pip install playwright`, run `python -m playwright install chromium`, then `python check_browser.py`. Set the Y4M environment variable to an absolute path to a consented, centered single-face YUV4MPEG2 clip for the optional virtual webcam test. Without it, the browser checks run the synthetic demo only.

## Dependencies and scope

The local vendor files come from [face-api.js by Vincent Mühler](https://github.com/justadudewhohacks/face-api.js/tree/a86f011d72124e5fb93e59d5c4ab98f699dd5c9c), including the bundled JavaScript, Tiny Face Detector and tiny 68-point landmark weights. See the [upstream MIT license](vendor/LICENSE). The app uses pretrained models for face localization and landmarks. The event rules are hand-coded. There is no face identity matching, custom fatigue training or ESP32 connection in this version.
