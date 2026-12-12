# MetalGuard 2.0 • Real-image feasibility report

**Question.** Can a simple detector calibrated from known-good parts reliably identify visible differences on real metal nuts? Could supervised labels improve the result?

## Data and method

This independent research study used MVTec AD metal-nut photographs from [this pinned derivative split](https://github.com/sparsh0106/industrial-edge-defect-detection/tree/95726262c499314051788111626890bde9081735/dataset). Image credit goes to MVTec Software GmbH, [MVTec AD](https://www.mvtec.com/research-teaching/datasets/mvtec-ad), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). See Bergmann et al., [The MVTec Anomaly Detection Dataset](https://doi.org/10.1007/s11263-020-01400-4). Use is limited to noncommercial research under those terms. Obtain separate permissions and data before any industrial use.

The [baseline manifest](manifest.csv) and [comparison manifest](comparison.csv) identify each file, partition and SHA-256. The 157 files had distinct hashes. Physical part identity cannot be guaranteed from hashes. This is a third-party split, not the official MVTec benchmark protocol. No images came from FAW or from the student's camera.

We center-cropped each frame to 256 × 256, estimated background intensity from the corners and analyzed the metal region. The 34 features include foreground area, radial brightness and occupancy, local texture, color spread and high-frequency intensity changes. Orientation and spatial detail can be lost when pooled across a whole region.

**Baseline.** Sixteen clean training photos set per-feature medians and robust scales. The score averages the four largest absolute standardized deviations. The threshold is the greater of 3 and 1.25 times the 95th percentile of training scores. It was 5.377 on this subset. The method is easy to calibrate but is sensitive to pose variation. Median processing time was 29.72 ms and p95 was 31.08 ms for decoding and scoring 36 local PNGs. This excludes capture, serial and logging.

**Exploratory comparison.** After reviewing the baseline result, we trained 300 randomized decision trees on 121 images from the mirror's training split, including the original 16 clean examples, 40 additional clean and 65 labeled defects. The model predicts five categories. A combined non-good vote of at least 0.5 flags a part. The same test set was used again without training on those files. The comparison changes both the learning method and training data. Its results require independent replication.

## Results

| Ground truth | Test images | Baseline flags | Supervised flags |
|---|---:|---:|---:|
| Bent | 4 | 0 | 4 |
| Color | 3 | 1 | 2 |
| Flipped | 4 | 0 | 4 |
| Scratch | 3 | 0 | 3 |
| Clean | 22 | 0 | 6 |

| Measure | Baseline | Supervised |
|---|---:|---:|
| Recall | 1/14 (7.14%) | 13/14 (92.86%) |
| False flag rate | 0/22 (0%) | 6/22 (27.27%) |
| Precision | 1/1 | 13/19 (68.42%) |
| Missed defects | 13 | 1 |

[Baseline measurements](evidence/real.csv) · [Supervised measurements](evidence/comparison.csv)

The supervised model missed color_009 at a non-good vote of 0.4833. The baseline flagged that particular photo. The supervised model also flagged good_test_001 at 0.7567. The small test set and six false alarms preclude production claims. A single additional miss would change recall by 7.14 percentage points.

## Bench verification

Three real PNGs were converted to JPEG at quality 95 and replayed over loopback HTTP. A simulated serial device echoed the command ID. The baseline bridge produced REVIEW for good_test_000, FLAG for color_009 and REVIEW for scratch_003. The latter was a missed scratch, demonstrating why REVIEW must never mean accepted. These checks cover software transport only. Physical firmware compilation, board flashing, camera focus, real serial behavior and indicator timing remain unverified.

## Decision

Keep all physical inspections under human review. The live script intentionally fits a new one-class baseline using local calibration photos. It does not apply the research model to an unknown camera or automatically pass parts. Next, independently label and split physical parts by identity, include varied finishes and lighting, collect hard negatives and measure per-defect recall, false flags, capture failures and total elapsed time on new parts. No connection to factory controls is appropriate for this prototype.
