# MetalGuard 2.0 • Two-board inspection bench

Independent student project inspired by a visit to FAW, Changchun. The operator checks every part. The station has no automatic acceptance, sorting or factory-control output.

[Hardware and Windows guide](SETUP.md) · [Real-image report](REPORT.md) · [Recorded results](evidence/comparison.csv) · [Download source bundle](MetalGuard2.zip)

```mermaid
flowchart TD
  A[ESP32-CAM] -->|Wi-Fi JPEG| B[Windows PC]
  C[Local known-good frames] --> D[Calibrate one-class detector]
  D --> B
  B --> E{Image check and anomaly score}
  E -->|Unusable or below limit| F[REVIEW]
  E -->|Above limit| G[FLAG]
  F --> H[USB serial to WROOM]
  G --> H
  H --> I[Amber always on and red for flag]
  H -->|Matching acknowledgment| J[PC inspection log]
  B --> J
```

## What was measured

On 36 real MVTec AD photos from a third-party split, the one-class approach flagged 1 of 14 defects. A supervised comparison using labeled examples flagged 13 of 14, with 6 false flags on 22 normal parts. The second model is an offline experiment. The live bench calibrates from your own known-good photos and always requires human review. See [the report](REPORT.md) for limitations.

## Run without boards

Use Python 3.12. Download and extract the source bundle or clone this repository. Open PowerShell in the folder containing station.py.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v
```

For noncommercial research only, review the [MVTec AD license](https://www.mvtec.com/research-teaching/datasets/mvtec-ad) before downloading. The fetch script downloads 157 PNGs from a pinned [third-party split](https://github.com/sparsh0106/industrial-edge-defect-detection/tree/95726262c499314051788111626890bde9081735/dataset) and verifies SHA-256 hashes. The photos are excluded from this repository and bundle.

```powershell
.\.venv\Scripts\python.exe fetch_photos.py
.\.venv\Scripts\python.exe benchmark.py photos
.\.venv\Scripts\python.exe compare.py photos
.\.venv\Scripts\python.exe replay.py photos
```

The replay serves three re-encoded real photos from a temporary loopback HTTP camera and simulates serial acknowledgments. After flashing the WROOM, append its port to replay.py, e.g. `replay.py photos COM5`, to replace the simulated indicator with your board. Replay logs stay under local/replay. Benchmark outputs stay under local. The original measurements are in evidence.

## Source map

| File | Purpose |
|---|---|
| [station.py](station.py) | Camera acquisition, local calibration, USB protocol and logging |
| [indicator.ino](indicator/indicator.ino) | WROOM firmware and five-second timeout |
| [detector.py](detector.py) | Thirty-four visual features and robust distance from known-good parts |
| [benchmark.py](benchmark.py) | One-class reference experiment |
| [compare.py](compare.py) | Supervised Extra Trees experiment |
| [test_station.py](test_station.py) | Camera and serial stand-ins, invalid-frame and failure tests |
| [replay.py](replay.py) | End-to-end JPEG replay with optional physical WROOM |

The synthetic [earlier study](../metalguard-study/README.md) is a different experiment. Its performance does not transfer to this bench.
