# MetalGuard • Can two detectors catch the same surface defects?

**Abdifatah Abdi Bile (贝尔) · Independent undergraduate project · December 2026**

## Finding

On the synthetic test set, logistic regression detected one more defect and incorrectly flagged one fewer clean part than a connected-area rule. The methods agreed on 238 of 240 images, including one **missed pit**. Routing disagreements to a reviewer therefore cannot catch every error. The small differences do not establish that one method is better on physical parts.

## Problem and scope

A parts inspector needs to know which components deserve a second look, where to look, and what defects the camera could miss. A visit to FAW and the Hongqi Automotive Museum in Changchun motivated this study. It evaluates a software experiment for a fixed inspection fixture. It uses no proprietary data and makes no assessment of FAW's equipment, practices or quality.

## Experimental design

The generator creates a 160 × 160 grayscale hexagonal nut with a central opening, a brightness gradient and fine horizontal texture. The inset mask excludes the background, hole and edges. Noise, row offsets and global exposure vary per frame. Uneven lighting adds a sinusoidal intensity field. Synthetic defects are dark circular pits or short linear scratches with variable size and contrast. Each split has equal numbers of clean and defective images, with half the defects of each type. Both lighting modes appear equally often within each class.

| Partition | Seed | Clean | Scratch | Pit | Use |
|---|---:|---:|---:|---:|---|
| Training | 31 | 120 | 60 | 60 | Fit feature scaling and model weights |
| Validation | 47 | 60 | 30 | 30 | Select both decision thresholds |
| Test | 89 | 120 | 60 | 60 | Compare the frozen methods |

Every image uses a separate random stream keyed by seed and index. These are independent draws from one generator with shared geometry. There is no independent camera, material batch or factory in the test set. Repeated generation reproduces the same observations.

## Detection pipeline

1. Subtract the ideal reference. Estimate the local intensity shift using a 21 × 21 neighborhood weighted by the face mask. Take the absolute residual after subtracting that shift.
2. Keep residuals above 19 intensity units with at least three above-threshold pixels in a 3 × 3 neighborhood including the center. Group eight-connected pixels. The overlay marks the largest group, which may be unrelated to the true defect.
3. **Rule** — flag when the largest region contains at least four pixels.
4. **Learned model** — standardize five features and fit logistic regression. Inputs are maximum region area, peak 3 × 3 mean residual, median face residual, peak divided by median plus one in the denominator, and total surviving pixels. Flag when the model score reaches 0.213319. The score is not a calibrated probability of a real defect.
5. The validation sweep maximizes the mean of recall and specificity, breaking ties in favor of higher recall. The neighborhood settings above were fixed in code. Neither detector receives the label, image ID or lighting category as input.
6. Both positive gives FLAG. Both negative gives CLEAR. Disagreement, a nearly uniform frame or more than 5% near-clipped face pixels gives REVIEW. All three are advisory labels.

## Test results

Recall is detected defects divided by all defects. False rejection is clean parts flagged divided by all clean parts. Each row describes a binary detector before the review policy.

| Lighting | Method | Detected | Missed | Clean flagged | Clean cleared | Recall | False rejection |
|---|---|---:|---:|---:|---:|---:|---:|
| Diffuse | Area | 59 | 1 | 1 | 59 | 98.33% | 1.67% |
| Diffuse | Logistic | 59 | 1 | 0 | 60 | 98.33% | 0% |
| Uneven | Area | 59 | 1 | 0 | 60 | 98.33% | 0% |
| Uneven | Logistic | 60 | 0 | 0 | 60 | 100% | 0% |
| Combined | Area | 118 | 2 | 1 | 119 | 98.33% | 0.83% |
| Combined | Logistic | 119 | 1 | 0 | 120 | 99.17% | 0% |

A single additional miss changes combined recall by 0.83 percentage points. Zero false flags in 120 clean examples is compatible with a nonzero error rate. The lighting groups contain different images, so this comparison cannot isolate the causal effect of lighting.

### Review workload and errors

| Joint decision | Clean | Defective | Action for the demonstrator |
|---|---:|---:|---|
| CLEAR | 119 | 1 | Include in independent audit sampling |
| REVIEW | 1 | 1 | Compare with a reference manually |
| FLAG | 0 | 118 | Inspect the candidate region |

- **MG-028** was a diffuse-light pit. No candidate pixels survived filtering. The model score was 0.103. Both methods missed it. A useful next experiment would compare the current filter with a smaller neighborhood on a fresh set of low-contrast pits.
- **MG-065** was clean. A four-pixel region reached the rule threshold. The model score was 0.177, so the joint decision was REVIEW.
- **MG-158** contained an uneven-light scratch. The largest region had one pixel. A model score of 0.250 sent it to REVIEW, preventing a rule-only clearance.

### Timing

On the recorded Linux x86-64 run with Python 3.12.16, median combined feature extraction and prediction took **1.348 ms** per test frame. The 95th percentile was **1.827 ms**. The timer excludes capture, image decoding, training, quality checks after prediction, report generation and any physical handling. These measurements do not establish production throughput.

## What remains before a physical trial

Use a fixed camera, a centered nut and consistent diffuse lighting. Record part IDs and capture settings. Have an independent reviewer label each physical part. Keep all views of a given part in one partition. Capture paired lighting conditions for every part, then freeze the thresholds before testing on a new batch. Report counts for every defect type, review workload and end-to-end delay. Audit cleared parts for misses. Obtain site approval before using plant images or equipment.

The current system cannot inspect internal defects, the cropped rim or threads. Rotation, motion blur, glare and different finishes could invalidate these results. The model was trained on synthetic images only. No physical camera, ESP32, actuator, pretrained neural network or production integration was tested.

## Reproduction and evidence

Follow the [setup guide](README.md). The [generator and analysis](study.py), [individual measurements](evidence/results.csv) and [machine-readable summary](evidence/summary.json) document this run. Compare decisions and counts across reruns. Timings vary with hardware and system load. The evidence comes entirely from this experiment.
