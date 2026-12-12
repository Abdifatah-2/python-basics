# MetalGuard • Automotive surface inspection

**An independent computer vision study inspired by a visit to FAW in Changchun.**

Can a small camera-based inspection tool help an operator find scratches and pits while limiting unnecessary rechecks? This experiment compares a pixel-area rule and logistic regression on identical simulated parts. Open the dashboard to inspect individual decisions, including the pit both methods missed.

[Watch or download the 30-second demo](demo.mp4) · [Technical report](REPORT.md) · [Test data](evidence/results.csv) · [Source](study.py)

![Inspection dashboard with a simulated scratch highlighted](preview.jpg)

## Try it without installing Python

Download [viewer.zip](viewer.zip), extract it and open **index.html** in a browser. All 240 simulated test frames are embedded. Select **Review** to see two disagreements, then **Missed defects** to find MG-028. Select a lighting condition to filter the table and export the visible rows. Summary cards always describe the full test.

## Measured results on synthetic data

| Method | Defects caught | Clean parts flagged |
|---|---:|---:|
| Connected-area rule | 118 / 120 | 1 / 120 |
| Logistic regression | 119 / 120 | 0 / 120 |

The two methods use the same features and share a blind spot. One pit was cleared by both. Two disagreements were routed to review. These results have no factory validation. The demo has no connection to FAW systems.

## Architecture

```mermaid
flowchart TD
  A[Seeded nut generator] --> B[Training set · 240]
  A --> C[Validation set · 120]
  A --> D[Test set · 240]
  B --> E[Fit scaler and logistic model]
  E --> F[Select thresholds]
  C --> F
  F --> G[Freeze both detectors]
  D --> H[Remove local lighting shifts]
  I[Optional aligned photo pair] --> H
  H --> J[Extract five features]
  G --> K[Area rule]
  G --> L[Logistic score]
  J --> K
  J --> L
  K --> M[Compare decisions and check exposure]
  L --> M
  M --> N[Study dashboard and CSV]
  M --> O[Photo overlay and JSON]
```

## Reproduce the study on Windows

Install Python 3.12 and Git. In PowerShell, run the following commands. Skip the clone if you already have the repository and have updated it.

```powershell
git clone https://github.com/Abdifatah-2/python-basics.git
cd python-basics/metalguard-study
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe study.py
Start-Process .\output\index.html
```

On Linux or macOS, from this folder use the following commands, then open output/index.html.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python study.py
```

The [ten tests](test_study.py) check repeatability, split balance, exposure correction, region localization, quality control, calibration, metrics and two recorded edge cases. New runs write to output/ and leave the recorded evidence untouched.

## Try a pair of photographs

Use square, aligned photos of the same nut geometry with the same magnification. Position the hole at the center, with the nut spanning roughly 80% of the image width. The face mask is fixed. The app does not register or rotate the photographs. Use a clean part as the first image.

```powershell
.\.venv\Scripts\python.exe study.py --pair reference.jpg sample.jpg
```

Read the JSON in the terminal and open output/candidate.jpg. Any box shows the largest candidate even if below threshold. This optional mode still uses synthetic calibration. Never use it to release parts or operate machinery. Keep private photos out of Git.

For the separate ESP32-CAM workflow and SQLite log, see [the original inspection prototype](../metal-defect-inspection/README.md). This study runs independently and does not control hardware.
