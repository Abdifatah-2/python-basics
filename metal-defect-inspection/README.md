# Metal Part Defect Inspection

An offline-first quality inspection prototype intended for exploring metal-part inspection at the Hongqi Fangrong plant. It compares a captured metal-part image with a known-good reference, highlights suspected surface or geometry differences, produces a PASS/FAIL decision, and records the result in SQLite. It has not been validated or deployed at the plant.

## What it does

- Compares a sample image with a known-good reference
- Normalizes global lighting differences
- Automatically aligns small X/Y camera or fixture shifts
- Segments meaningful changed regions
- Draws numbered defect boxes on an overlay
- Applies configurable defect-size and defect-ratio limits
- Records part ID, operator, timestamp, verdict, and metrics
- Saves named calibration profiles with a reference and thresholds per part number
- Learns recommended thresholds from batches of verified-good and known-defective images
- Reports false-accept rate, false-reject rate, and balanced accuracy on the calibration batch
- Keeps raw images off disk by default
- Provides both a local web interface and command-line mode
- Includes an ESP32-CAM trigger/capture controller and a low-overhead raw-JPEG API

## Quick start

```bash
cd metal-defect-inspection
python3 -m pip install -r requirements.txt
python3 generate_examples.py
python3 -m app.server --host 127.0.0.1 --port 3000
```

Open `http://127.0.0.1:3000` and try:

- Reference: `examples/reference-good.png`
- Passing sample: `examples/sample-pass.png`
- Failing sample: `examples/sample-fail-scratch.png`

## Command line

```bash
python3 -m app.cli \
  --reference examples/reference-good.png \
  --sample examples/sample-fail-scratch.png \
  --output inspection-overlay.png
```

Exit code `0` means PASS and exit code `2` means FAIL.

## ESP32-CAM integration

A normal ESP32 DevKit has no built-in camera. Start with image uploads on your PC; the included capture firmware requires an AI Thinker ESP32-CAM. The Python service performs the inspection, not the ESP32.

This prototype has no login or API authentication. Use localhost for initial testing and only a trusted, isolated network for camera experiments; do not expose it directly to the internet. Wi-Fi credentials belong in the ignored `config.h`, never in GitHub.

The recommended production architecture keeps image analysis on a local PC or industrial edge computer and uses the ESP32-CAM for capture, trigger input, and PASS/FAIL outputs. See [`esp32/README.md`](esp32/README.md) for firmware, wiring, flashing, LAN configuration, PLC isolation, and fail-safe guidance.

If this is your first ESP32 project, start with [`esp32/beginner/01-led-blink`](esp32/beginner/01-led-blink) and confirm the built-in light blinks before continuing to sensors, Wi-Fi, or camera control.

Run the PC service on the factory LAN:

```bash
python3 -m app.server --host 0.0.0.0 --port 3000
```

Create a calibration profile in the web interface, put the same profile ID in `esp32/config.h`, and flash `esp32/metal_inspection_camera.ino`.

## Run tests

```bash
python3 -m unittest discover -s tests -v
```

## Production setup requirements

The baseline assumes consistent image capture. For usable plant results:

1. Mount the camera rigidly above the fixture.
2. Use diffuse, enclosed lighting to prevent reflections from bare metal.
3. Use a fixture or locator pins so every part has the same position and rotation.
4. Capture separate references and thresholds for each part number and camera station.
5. Calibrate with verified good parts and known defects before using automatic rejection.
6. Require operator review until false-accept and false-reject rates meet the plant's target.

## Thresholds

- **Pixel difference**: sensitivity to local brightness/appearance changes.
- **Minimum area**: ignores isolated sensor noise and tiny specks.
- **Maximum defect ratio**: maximum accepted fraction of changed pixels.
- **Maximum alignment shift**: largest X/Y correction accepted before treating placement as invalid.

## Calibration profiles

Select a known-good reference, enter the part number, tune the thresholds, and choose **Save current setup as profile**. Operators can then select that profile without uploading the reference for every inspection. Profiles are stored locally under `data/profiles/`.

## Automatic calibration

Open **Automatic threshold calibration**, then select additional verified-good images and, ideally, representative known defects. The tool searches multiple pixel-difference thresholds, recommends an acceptance limit, and reports performance on that batch. The recommended values populate the inspection controls and can then be saved as a part profile.

Calibration metrics from a small batch are preliminary. Before production use, evaluate on a separate, representative validation set collected across shifts, material lots, tool wear, lighting drift, and every defect class that must be rejected.

Start conservatively. Measure performance on a labeled validation set rather than choosing limits from one or two samples.

## Recommended next phase

Reference comparison is a fast baseline, not a complete industrial vision system. Real production images should be labeled into categories such as scratch, crack, dent, corrosion, burr, missing hole, wrong geometry, or contamination. With enough examples, replace or augment the baseline with a trained segmentation model and validate it per part number, camera, lighting setup, and defect class.

## Safety and quality note

This MVP must not be used as the sole authority for product release or automatic line rejection until it has passed a documented measurement-system analysis, validation on representative production data, and approval by the plant's quality team.

