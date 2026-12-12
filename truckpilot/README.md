# TruckPilot • Owner-operator trip ledger

A driver buys diesel in Iowa, crosses Illinois and delivers in Indiana. Where should the purchase appear? How much does an unpaid drive to pickup change the value of the next offer? TruckPilot keeps the fuel receipt in the state of purchase, records miles by state and lets the driver compare load offers with a personal earnings target.

[Download the offline app](TruckPilot.zip) · [Watch the 25-second walkthrough](demo.mp4) · [Read the validation report](REPORT.md)

![Quarterly overview with fictional trips through Iowa, Illinois and Indiana](preview.jpg)

## Start in two minutes

1. Download TruckPilot.zip from this folder using GitHub's raw download button. Extract it to a permanent folder.
2. Open TruckPilot.html in a modern browser. No account, server or installation is required.
3. Explore the fictional sample. Switch between 2026 Q3 and Q4 or try the load calculator. Change the unpaid miles from 75 to zero.
4. Choose **Open my ledger**, then **Add entry**. Use one row per state and repeat the same load ID across state lines. Enter revenue and each expense only once. If a fuel receipt is the only event, leave the mileage at zero.
5. Export the selected quarter to CSV for review. **Back up all entries** downloads a JSON copy for later restoration. A CSV export cannot restore your records.

The sample is separate from personal entries. The browser stores personal entries locally when available. Moving or renaming the HTML file, switching browsers, using private mode or clearing site data can make records unavailable. Keep a backup in a private folder. Restore replaces the entire personal ledger after confirmation. Use one tab at a time.

## Architecture

```mermaid
flowchart TD
  A[State trip entry] --> B[Validate date and units]
  C[JSON backup] --> B
  B --> D[Personal ledger]
  D --> E[Browser storage]
  D --> F[Quarter filter]
  G[Fictional examples] --> F
  F --> H[State totals and cash summary]
  F --> I[CSV export]
  D --> J[JSON backup]
  K[Offer and truck assumptions] --> L[Fuel estimate and target offer]
```

[ledger.js](ledger.js) holds input validation and calculations. [app.js](app.js) handles the browser interface and storage. [template.html](template.html) holds the design. [build.py](build.py) embeds both scripts into the downloadable file. These files have no remote runtime dependencies.

## Developer setup

From the truckpilot folder with Python 3 and Node.js 20 or newer installed, run the following.

```sh
python build.py
node --test test.js
python -m zipfile -c TruckPilot.zip TruckPilot.html
```

The optional browser checks use a temporary Chromium profile and fictional data.

```sh
python -m pip install playwright
python -m playwright install chromium
python browser_test.py
```

## Boundaries

USD, US gallons and calendar quarters. Cash after entered costs may omit insurance, financing, depreciation, owner pay, taxes or other costs. Fuel purchases and estimated fuel consumption are distinct. This app does not calculate tax liability, determine eligible fuel credits, generate an official IFTA return, select truck routes or sync to a cloud account. Backups and browser storage are unencrypted. All published data is fictional.
