# DriveGuard • Timing and integration study

## Question

How does measurement frequency affect a duration-based detector when brief tracking losses are possible? A camera can deliver frames more slowly than a browser draws the dashboard. Counting frames alone would make the duration depend on the machine.

## Method

The app applies a pretrained face detector and 68-point landmark model. It uses the median of 20 consecutive valid observations as the webcam baseline. Eye opening is the mean across both eyes of two vertical lid distances divided by twice the eye width. Mouth opening divides the inner lip gap by inner mouth width. Head offset projects the displacement of the nose from the midpoint of the eyes onto the eye axis and normalizes by eye separation. The offset is a geometric proxy, not an angle or gaze estimate.

| Signal | Trigger condition | Minimum observed duration |
|---|---|---:|
| Low eye opening | Below 65% of baseline | 1.2 s |
| Mouth open | Above both 0.45 and baseline plus 0.30 | 1.5 s |
| Head offset | Change from baseline exceeds 0.27 | 1.2 s |

These settings are experimental, without clinical or road validation. Each event fires once until its condition clears. Timers reset if no usable face is present or if observations are more than 0.5 s apart. The CSV reports first observation, trigger time, last matching observation and elapsed observed duration. Endpoints are sampled estimates.

## Reproducible timing experiment

[experiment.js](experiment.js) samples the same 15-second synthetic sequence at six rates. Eye opening drops at 2 s for 2 s. The mouth opens at 5 s for 2.5 s. Offset starts at 8.5 s for 2.5 s. Tracking is unavailable from 12 to 13 s. The replay supplies ratios directly, bypassing camera inference. The table shows trigger timestamps in seconds.

| Hz | Events | Eyes | Mouth | Offset |
|---:|---:|---:|---:|---:|
| 1 | 0 | — | — | — |
| 2 | 3 | 3.500 | 6.500 | 10.000 |
| 5 | 3 | 3.200 | 6.600 | 9.800 |
| 10 | 3 | 3.200 | 6.500 | 9.700 |
| 15 | 3 | 3.200 | 6.533 | 9.733 |
| 30 | 3 | 3.200 | 6.500 | 9.700 |

At 1 Hz each gap exceeds the continuity limit, so no event can accumulate. At 2 Hz the eye and offset events triggered 0.3 s later than at 10 Hz. Exactly 2 Hz leaves no tolerance for jitter. The dashboard warns when samples are too far apart. These are logic checks with a deterministic signal, not estimates of driver detection accuracy.

## Integration evidence

Fourteen Node tests cover short blinks, sustained and overlapping changes, recovery, missing tracking, reversal of timestamps, calibration and replay. Chromium exercised playback, three-row CSV download and narrow viewport layout. A separate virtual camera check passed a repeated cropped still from the [scikit-image astronaut sample](https://github.com/scikit-image/scikit-image/blob/v0.22.0/skimage/data/astronaut.png) through local model loading, camera acquisition, landmark inference, calibration and shutdown. It did not test a moving driver. The test image is excluded from the distribution.

## Limitations and next experiment

Camera placement, lighting, reflections, glasses, head roll, talking and natural facial variation can affect the measurements. The app cannot distinguish a yawn from speech, or establish that a head movement is distracting. A repeated still cannot validate motion tracking. There was no physical webcam test or on-road evaluation. Before drawing conclusions, use consented, independently annotated stationary recordings, separate participants across evaluation sets, and report missing-frame rate, false events per minute and event timing errors. Do not rely on this prototype for driving decisions.
