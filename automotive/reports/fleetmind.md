# FleetMind • Technical note

A dispatcher needs to identify which truck contributes most to fuel consumption above a chosen efficiency target.

[Source](../projects/fleetmind.py) · [Test cases](../tests/test_upgrades.py) · [Setup](../README.md) · [Video at 00:15](https://github.com/Abdifatah-2/python-basics/raw/main/automotive/walkthrough.mp4#t=15)

## Method

Aggregate miles, gallons and hours per truck. Rank by the positive portion of gallons used minus miles divided by target MPG. Retain the last position in input order. Compute fleet MPG using fleet totals.

## Reproducible result

Run the dashboard, choose FleetMind and use Reset demo. The input is synthetic. Run the test suite from the main setup guide for the additional checks.

The four trips covered three trucks. Fleet efficiency was 6.32 MPG. T02 used 5.33 gallons above the 6 MPG target even though the fleet average exceeded it. The repeated T01 ID retained the last coordinates.

## Limitations

Use fuel consumed rather than purchases. Payload, grade, idling and weather are omitted. Positions are reported snapshots, not live tracking.
