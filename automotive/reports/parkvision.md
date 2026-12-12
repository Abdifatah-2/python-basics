# ParkVision • Technical note

An overhead parking monitor needs to distinguish strong scene changes from a small obstruction in a bay.

[Source](../projects/parkvision.py) · [Test cases](../tests/test_upgrades.py) · [Setup](../README.md) · [Video at 00:20](https://github.com/Abdifatah-2/python-basics/raw/main/automotive/walkthrough.mp4#t=20)

## Method

Subtract estimated global light change using grid margins. Compute the fraction of pixels exceeding the intensity threshold in each of eight bays. Coverage below 8% suggests free, at least 22% suggests occupied, and intermediate coverage is uncertain.

## Reproducible result

Run the dashboard, choose ParkVision and use Reset demo. The input is synthetic. Run the test suite from the main setup guide for the additional checks.

Five synthetic vehicles gave five occupied and three free bays. An empty-to-empty comparison gave eight free. A partial dark patch changed one bay to uncertain while seven stayed free.

## Limitations

Fixed overhead geometry and an empty reference are required. Shadows, snow or pedestrians may change the result. No vehicle identity is inferred.
