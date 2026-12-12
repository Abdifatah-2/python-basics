# BatteryIQ • Technical note

An analyst reviewing a discharge log needs to see how much energy was delivered and whether long sampling gaps affect interpretation.

[Source](../projects/batteryiq.py) · [Test cases](../tests/test_upgrades.py) · [Setup](../README.md) · [Video at 00:10](https://github.com/Abdifatah-2/python-basics/raw/main/automotive/walkthrough.mp4#t=10)

## Method

Trapezoidally integrate current for ampere-hours and instantaneous voltage times current for watt-hours. Flag intervals wider than three times the median sample interval.

## Reproducible result

Run the dashboard, choose BatteryIQ and use Reset demo. The input is synthetic. Run the test suite from the main setup guide for the additional checks.

The sample delivered 49.5 Ah, 90% of a 55 Ah rating, and about 18.26 kWh. A separate trace at 0, 1, 2 and 10 seconds detected one wide gap. A two-point varying-power check returned 0.35 kWh.

## Limitations

Interpolation across missing samples can hide transients. The ratio depends on a full discharge at comparable conditions and cannot certify health or safety.
