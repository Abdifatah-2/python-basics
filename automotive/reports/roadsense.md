# RoadSense • Technical note

A road survey reviewer needs to triage long dark marks separately from wider regions in surface photographs.

[Source](../projects/roadsense.py) · [Test cases](../tests/test_upgrades.py) · [Setup](../README.md) · [Video at 00:25](https://github.com/Abdifatah-2/python-basics/raw/main/automotive/walkthrough.mp4#t=25)

## Method

Subtract smoothed intensity from a local background estimate. Apply morphological opening and connected components. Ignore regions smaller than 180 pixels. Use the square root of the coordinate covariance eigenvalue ratio as elongation, with a threshold of three.

## Reproducible result

Run the dashboard, choose RoadSense and use Reset demo. The input is synthetic. Run the test suite from the main setup guide for the additional checks.

The example yielded one elongated mark and one broad patch covering 1.50% of the frame together. A uniform gray control produced zero candidates.

## Limitations

Shape is not a diagnosis. Shadows and paint may trigger candidates. A single grayscale view cannot establish physical depth or road safety.
