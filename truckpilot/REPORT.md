# TruckPilot • Validation report

## Research question

How does unpaid travel to pickup affect an owner-operator's assessment of a load? Can a local ledger preserve state-level records while producing consistent totals across many trips?

## Scenario experiment

Hold the load offer at $1,450, loaded distance at 500 miles, fuel economy at 6.5 MPG, fuel price at $3.80 per gallon, other costs at $420 and desired cash after costs at $1.25 per total mile. Change only the pickup distance.

| Pickup miles | Total miles | Estimated fuel | Target offer | Offer minus target |
|---:|---:|---:|---:|---:|
| 0 | 500 | $292.31 | $1,337.31 | +$112.69 |
| 75 | 575 | $336.15 | $1,474.90 | −$24.90 |

The extra 75 miles raise the unrounded target by about $137.60. The same offer crosses from above to below the target. Calculations use full precision until display. This is a controlled arithmetic example using fictional inputs. It does not predict actual earnings.

Estimated fuel cost equals total miles divided by MPG times price per gallon. Target offer equals estimated fuel cost plus entered costs plus desired cash per mile times total miles. The actual trip ledger instead deducts the cash paid for fuel. A full tank may support several loads, so a single purchase can distort a single trip's cash result.

## Verification

The [automated suite](test.js) passed 15 tests on Node.js 24.24.0. Cases include malformed dates, quarter boundaries, invalid state codes, spreadsheet formula input, missing fields, money precision, zero-distance stops, zero MPG and cross-state fuel accounting.

For the scale check, the test generated 10,000 rows using deterministic integer sequences and accumulated expected cents and miles separately before conversion to ledger rows. The ledger matched **$1,297,050.00** cash remaining and **2,748,900 miles** exactly. This verifies the arithmetic of one generated workload. It does not measure storage capacity, field accuracy or mobile rendering speed.

The [browser test](browser_test.py) ran in headless Chromium. It checked the sample quarter switch, six-row CSV export, offer comparison, a personal record saved through reload, correction of an expense, deletion, JSON recovery and horizontal page fit at 390 pixels. The walkthrough uses generated entries. No private fuel receipts or driver records were used.

## Open issues

Real drivers should reconcile mileage and payments against original records. An accidental repeated payment can inflate totals because duplicate load IDs are permitted for multi-state loads. Data is kept on one device and a restore replaces the current ledger. Browser storage limits vary. Further evaluation should cover anonymized driver records, multiple browsers and real-world usability.
