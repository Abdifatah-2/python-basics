# AutoPredict • Technical note

A maintenance team needs a check on whether a rising vibration trend predicts the next reading better than carrying forward the previous value.

[Source](../projects/autopredict.py) · [Test cases](../tests/test_upgrades.py) · [Setup](../README.md) · [Video at 00:05](https://github.com/Abdifatah-2/python-basics/raw/main/automotive/walkthrough.mp4#t=5)

## Method

Fit an expanding linear regression after three observations. Predict each successive reading before updating the centered sums. Compare mean absolute error against the last-value baseline. Use a final refit to extrapolate threshold crossing.

## Reproducible result

Run the dashboard, choose AutoPredict and use Reset demo. The input is synthetic. Run the test suite from the main setup guide for the additional checks.

Across four forward predictions the trend error averaged 0.115 mm/s compared with 0.250 mm/s for the flat baseline. The fitted line reached 3.2 mm/s after another 132.9 hours. Changing the final observation left its prior forecast unchanged.

## Limitations

The seven readings are fictional. Real degradation can be nonlinear and the projected crossing is not an estimate of remaining useful life.
