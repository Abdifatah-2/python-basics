# Automotive Lab

Ten interactive Python projects for factory inspection, vehicle data analysis and trucking operations. Run the dashboard locally, experiment with synthetic inputs, then import your own measurements or photographs. Each tool exports a CSV table.

![MetalGuard showing two changes on a simulated metal nut](dashboard.jpg)

## Start on Windows

Install Python 3.12 and Git. Open PowerShell in a folder where you want to keep the repository.

```powershell
git clone https://github.com/Abdifatah-2/python-basics.git
cd python-basics/automotive
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

On macOS or Linux, from this directory run the following commands.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open [the dashboard](http://127.0.0.1:8765) if it does not open automatically. Stop with Ctrl+C. The server binds to loopback and processes inputs in memory. Export your results before switching projects. Only use trusted files. Keep this development server local.

## Explore the projects

| Project | Method | Try it with the included sample |
| --- | --- | --- |
| [MetalGuard](projects/metalguard.py) | Exposure compensation, pixel differences and connected regions | Find the simulated pit and scratch. Raise the threshold to 150 to suppress both. |
| [TruckPilot](projects/truckpilot.py) | State mileage, purchased fuel and operating cash | Check 540 miles and $711 remaining. Change MPG to compare estimated use with purchases. |
| [DriveGuard](projects/driveguard.py) | Replay eye and head measurements with a gap-aware event timer | Raise duration to 2 seconds and see both short events disappear. |
| [AutoPredict](projects/autopredict.py) | Linear regression with the last point held out for error measurement | Change the threshold to 2.5 mm/s to see that it was already reached. |
| [FactoryVision](projects/factoryvision.py) | Compare six fixture zones with a complete assembly | Identify the missing components at positions 2 and 6. |
| [RoadSense](projects/roadsense.py) | Local contrast and morphological filtering | Inspect two dark patches. Compare with a shadow in a real photo. |
| [FleetMind](projects/fleetmind.py) | Combine trip records, retain last GPS fix and calculate weighted MPG | Compare three vehicles and locate the one below 6 MPG. |
| [BatteryIQ](projects/batteryiq.py) | Integrate current and power with the trapezoidal rule | Compare 49.5 Ah delivered with the 55 Ah rating. |
| [ParkVision](projects/parkvision.py) | Compare eight bays against an empty overhead view | Locate three free spaces. |
| [AutoDoc](projects/autodoc.py) | Rank text passages using TF-IDF and cosine similarity | Search for display brightness and check the returned source passage. |

## Data and limitations

- CSV tools expect the exact header order and units displayed in each editable sample. Use decimal points, UTF-8 and up to 20,000 rows. AutoDoc accepts plain text or Markdown with blank lines separating passages.
- Image tools accept PNG and JPEG files up to 12 megapixels each, with a combined encoded request limit of 18 MB. Inputs are resized to 640 × 400. Align paired photos before upload. FactoryVision and ParkVision require the demonstrated grid geometry.
- The examples are synthetic. Counts from these fixtures are reproducibility checks, not accuracy estimates. Test on independent labeled data before drawing performance conclusions. These tools have no FAW affiliation or plant validation.
- DriveGuard needs precomputed signals and has no live camera alert. FleetMind is a snapshot. TruckPilot does not file taxes. AutoPredict extrapolates one sensor trend. No module makes operational safety, service or quality decisions.
- For a separate inspection workflow with SQLite logging and optional ESP32-CAM firmware, see the [existing metal inspection project](../metal-defect-inspection/README.md).

## Code and tests

The [local server](app.py) maps each project to a Python module. [CSV validation](common.py) and [image routines](vision.py) are shared. The [browser client](static/app.js) renders tables, previews and CSV exports. The server has no cloud API dependency.

With the virtual environment active, run `python -m unittest discover -s tests -v`. On Windows you can use `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` without activating it. The [tests](tests/test_lab.py) cover all ten projects, including missing observations, invalid coordinates, numeric checks and unchanged reference images.
