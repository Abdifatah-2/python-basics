from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any, Sequence

from PIL import Image

from .inspection import InspectionConfig, inspect_part


ImageSource = str | Path | bytes | bytearray | Image.Image


@dataclass(frozen=True)
class ValidationMetrics:
    good_count: int
    defect_count: int
    true_accepts: int
    false_rejects: int
    true_rejects: int
    false_accepts: int
    false_reject_rate: float
    false_accept_rate: float | None
    balanced_accuracy: float | None


@dataclass(frozen=True)
class CalibrationResult:
    config: InspectionConfig
    metrics: ValidationMetrics
    good_defect_ratios: list[float]
    defective_defect_ratios: list[float]
    tested_thresholds: list[int]

    def to_dict(self) -> dict[str, Any]:
        return {
            "recommended_config": asdict(self.config),
            "metrics": asdict(self.metrics),
            "good_defect_ratios": self.good_defect_ratios,
            "defective_defect_ratios": self.defective_defect_ratios,
            "tested_thresholds": self.tested_thresholds,
        }


def _metrics(
    good_ratios: list[float],
    defective_ratios: list[float],
    decision_limit: float,
) -> ValidationMetrics:
    true_accepts = sum(ratio <= decision_limit for ratio in good_ratios)
    false_rejects = len(good_ratios) - true_accepts
    true_rejects = sum(ratio > decision_limit for ratio in defective_ratios)
    false_accepts = len(defective_ratios) - true_rejects
    good_recall = true_accepts / len(good_ratios)
    defect_recall = true_rejects / len(defective_ratios) if defective_ratios else None
    balanced_accuracy = (
        round((good_recall + defect_recall) / 2, 6)
        if defect_recall is not None
        else None
    )
    return ValidationMetrics(
        good_count=len(good_ratios),
        defect_count=len(defective_ratios),
        true_accepts=true_accepts,
        false_rejects=false_rejects,
        true_rejects=true_rejects,
        false_accepts=false_accepts,
        false_reject_rate=round(false_rejects / len(good_ratios), 6),
        false_accept_rate=(
            round(false_accepts / len(defective_ratios), 6)
            if defective_ratios
            else None
        ),
        balanced_accuracy=balanced_accuracy,
    )


def calibrate_inspection(
    reference: ImageSource,
    verified_good_images: Sequence[ImageSource],
    known_defective_images: Sequence[ImageSource] = (),
    base_config: InspectionConfig | None = None,
) -> CalibrationResult:
    if not verified_good_images:
        raise ValueError("At least one verified-good calibration image is required")
    if len(verified_good_images) > 50 or len(known_defective_images) > 50:
        raise ValueError("Calibration accepts at most 50 good and 50 defective images")

    base = base_config or InspectionConfig()
    base.validate()
    candidate_thresholds = list(range(12, 69, 4))
    best: tuple[tuple[float, float, float], CalibrationResult] | None = None

    for difference_threshold in candidate_thresholds:
        measurement_config = replace(
            base,
            difference_threshold=difference_threshold,
            maximum_defect_ratio=1.0,
        )
        good_ratios = [
            inspect_part(reference, image, measurement_config).defect_ratio
            for image in verified_good_images
        ]
        defective_ratios = [
            inspect_part(reference, image, measurement_config).defect_ratio
            for image in known_defective_images
        ]

        maximum_good = max(good_ratios)
        good_guard_band = max(0.00005, maximum_good * 0.25)
        upper_good_limit = min(1.0, maximum_good + good_guard_band)
        if defective_ratios and min(defective_ratios) > upper_good_limit:
            decision_limit = (upper_good_limit + min(defective_ratios)) / 2
        else:
            decision_limit = upper_good_limit
        decision_limit = round(max(0.00005, decision_limit), 6)

        metrics = _metrics(good_ratios, defective_ratios, decision_limit)
        recommended = replace(
            base,
            difference_threshold=difference_threshold,
            maximum_defect_ratio=decision_limit,
        )
        result = CalibrationResult(
            config=recommended,
            metrics=metrics,
            good_defect_ratios=good_ratios,
            defective_defect_ratios=defective_ratios,
            tested_thresholds=candidate_thresholds,
        )

        accuracy = metrics.balanced_accuracy if metrics.balanced_accuracy is not None else (1 - metrics.false_reject_rate)
        separation = (
            min(defective_ratios) - max(good_ratios)
            if defective_ratios
            else -max(good_ratios)
        )
        sensitivity_preference = -float(difference_threshold)
        rank = (accuracy, separation, sensitivity_preference)
        if best is None or rank > best[0]:
            best = (rank, result)

    assert best is not None
    return best[1]

