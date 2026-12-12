# FactoryVision • Technical note

An inspector needs to distinguish an empty fixture socket from a component that is present but off center.

[Source](../projects/factoryvision.py) · [Test cases](../tests/test_upgrades.py) · [Setup](../README.md) · [Video at 00:00](https://github.com/Abdifatah-2/python-basics/raw/main/automotive/walkthrough.mp4#t=0)

## Method

Estimate lighting drift from fixture margins. Within each of six zones, compare bright material area with the reference. Below 40% of the original area suggests a missing component. Otherwise flag centroid motion above eight pixels or an appearance change above the user threshold.

## Reproducible result

Run the dashboard, choose FactoryVision and use Reset demo. The input is synthetic. Run the test suite from the main setup guide for the additional checks.

Four positions matched. Position 2 was missing and position 6 shifted 17 pixels. A separate reference brightened by 25 levels produced zero flags.

## Limitations

Bright parts on a darker fixed jig are assumed. The 640 × 400 displacement is in pixels, with no physical calibration. A moved camera may look like several moved parts.
