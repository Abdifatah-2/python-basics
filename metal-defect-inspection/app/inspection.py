from __future__ import annotations

import base64
import io
from collections import deque
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


@dataclass(frozen=True)
class InspectionConfig:
    difference_threshold: int = 28
    minimum_defect_area: int = 24
    maximum_defect_ratio: float = 0.003
    blur_radius: float = 1.2
    morphology_size: int = 3
    maximum_alignment_shift: int = 12

    def validate(self) -> None:
        if not 1 <= self.difference_threshold <= 255:
            raise ValueError("difference_threshold must be between 1 and 255")
        if self.minimum_defect_area < 1:
            raise ValueError("minimum_defect_area must be positive")
        if not 0 <= self.maximum_defect_ratio <= 1:
            raise ValueError("maximum_defect_ratio must be between 0 and 1")
        if not 0 <= self.blur_radius <= 10:
            raise ValueError("blur_radius must be between 0 and 10")
        if self.morphology_size not in {1, 3, 5, 7, 9}:
            raise ValueError("morphology_size must be an odd value from 1 to 9")
        if not 0 <= self.maximum_alignment_shift <= 100:
            raise ValueError("maximum_alignment_shift must be between 0 and 100")


@dataclass(frozen=True)
class DefectRegion:
    x: int
    y: int
    width: int
    height: int
    area: int
    mean_difference: float


@dataclass(frozen=True)
class InspectionResult:
    verdict: str
    defect_ratio: float
    defect_pixels: int
    image_pixels: int
    score: float
    regions: list[DefectRegion]
    overlay_png: bytes
    difference_png: bytes
    config: InspectionConfig
    alignment_x: int
    alignment_y: int

    def to_dict(self, include_images: bool = True) -> dict[str, Any]:
        result: dict[str, Any] = {
            "verdict": self.verdict,
            "defect_ratio": self.defect_ratio,
            "defect_pixels": self.defect_pixels,
            "image_pixels": self.image_pixels,
            "score": self.score,
            "regions": [asdict(region) for region in self.regions],
            "config": asdict(self.config),
            "alignment": {"x": self.alignment_x, "y": self.alignment_y},
        }
        if include_images:
            result["overlay"] = bytes_to_data_url(self.overlay_png)
            result["difference_map"] = bytes_to_data_url(self.difference_png)
        return result


def load_image(source: str | Path | bytes | bytearray | Image.Image) -> Image.Image:
    if isinstance(source, Image.Image):
        return source.convert("RGB")
    if isinstance(source, (bytes, bytearray)):
        return Image.open(io.BytesIO(source)).convert("RGB")
    return Image.open(source).convert("RGB")


def decode_data_url(value: str) -> bytes:
    if not value.startswith("data:image/") or "," not in value:
        raise ValueError("Expected an image data URL")
    _, payload = value.split(",", 1)
    try:
        return base64.b64decode(payload, validate=True)
    except Exception as exc:
        raise ValueError("Image payload is not valid base64") from exc


def bytes_to_data_url(value: bytes) -> str:
    return "data:image/png;base64," + base64.b64encode(value).decode("ascii")


def image_to_png(image: Image.Image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()


def _normalize_lighting(reference: np.ndarray, sample: np.ndarray) -> np.ndarray:
    sample_std = float(sample.std())
    reference_std = float(reference.std())
    if sample_std < 1e-6 or reference_std < 1e-6:
        return sample
    normalized = (sample - float(sample.mean())) * (reference_std / sample_std)
    normalized += float(reference.mean())
    return np.clip(normalized, 0, 255)


def _estimate_translation(
    reference: np.ndarray,
    sample: np.ndarray,
    maximum_shift: int,
) -> tuple[int, int]:
    """Return the integer translation to apply to the sample using phase correlation."""
    if maximum_shift <= 0:
        return 0, 0
    height, width = reference.shape
    window = np.outer(np.hanning(height), np.hanning(width))
    reference_windowed = (reference - float(reference.mean())) * window
    sample_windowed = (sample - float(sample.mean())) * window
    reference_fft = np.fft.fft2(reference_windowed)
    sample_fft = np.fft.fft2(sample_windowed)
    cross_power = reference_fft * np.conj(sample_fft)
    cross_power /= np.maximum(np.abs(cross_power), 1e-9)
    correlation = np.abs(np.fft.ifft2(cross_power))
    peak_y, peak_x = np.unravel_index(np.argmax(correlation), correlation.shape)
    if peak_x > width // 2:
        peak_x -= width
    if peak_y > height // 2:
        peak_y -= height
    if abs(peak_x) > maximum_shift or abs(peak_y) > maximum_shift:
        return 0, 0
    return int(peak_x), int(peak_y)


def _shift_array(array: np.ndarray, shift_x: int, shift_y: int, fill: float) -> np.ndarray:
    shifted = np.full_like(array, fill)
    height, width = array.shape[:2]
    source_x1 = max(0, -shift_x)
    source_x2 = min(width, width - shift_x)
    source_y1 = max(0, -shift_y)
    source_y2 = min(height, height - shift_y)
    destination_x1 = max(0, shift_x)
    destination_x2 = destination_x1 + (source_x2 - source_x1)
    destination_y1 = max(0, shift_y)
    destination_y2 = destination_y1 + (source_y2 - source_y1)
    if source_x2 > source_x1 and source_y2 > source_y1:
        shifted[destination_y1:destination_y2, destination_x1:destination_x2] = array[
            source_y1:source_y2, source_x1:source_x2
        ]
    return shifted


def _connected_components(
    mask: np.ndarray,
    difference: np.ndarray,
    minimum_area: int,
) -> list[DefectRegion]:
    height, width = mask.shape
    visited = np.zeros(mask.shape, dtype=bool)
    regions: list[DefectRegion] = []

    for y in range(height):
        for x in range(width):
            if not mask[y, x] or visited[y, x]:
                continue
            queue: deque[tuple[int, int]] = deque([(x, y)])
            visited[y, x] = True
            pixels: list[tuple[int, int]] = []

            while queue:
                px, py = queue.popleft()
                pixels.append((px, py))
                for nx, ny in (
                    (px - 1, py),
                    (px + 1, py),
                    (px, py - 1),
                    (px, py + 1),
                ):
                    if (
                        0 <= nx < width
                        and 0 <= ny < height
                        and mask[ny, nx]
                        and not visited[ny, nx]
                    ):
                        visited[ny, nx] = True
                        queue.append((nx, ny))

            if len(pixels) < minimum_area:
                continue
            xs = [point[0] for point in pixels]
            ys = [point[1] for point in pixels]
            values = [float(difference[py, px]) for px, py in pixels]
            regions.append(
                DefectRegion(
                    x=min(xs),
                    y=min(ys),
                    width=max(xs) - min(xs) + 1,
                    height=max(ys) - min(ys) + 1,
                    area=len(pixels),
                    mean_difference=round(float(np.mean(values)), 2),
                )
            )

    return sorted(regions, key=lambda region: region.area, reverse=True)


def inspect_part(
    reference_source: str | Path | bytes | bytearray | Image.Image,
    sample_source: str | Path | bytes | bytearray | Image.Image,
    config: InspectionConfig | None = None,
) -> InspectionResult:
    config = config or InspectionConfig()
    config.validate()

    reference = load_image(reference_source)
    sample = load_image(sample_source)
    if reference.size != sample.size:
        reference = reference.resize(sample.size, Image.Resampling.BILINEAR)

    reference_gray = np.asarray(reference.convert("L"), dtype=np.float32)
    sample_gray = np.asarray(sample.convert("L"), dtype=np.float32)
    alignment_x, alignment_y = _estimate_translation(
        reference_gray,
        sample_gray,
        config.maximum_alignment_shift,
    )
    if alignment_x or alignment_y:
        sample_gray = _shift_array(
            sample_gray,
            alignment_x,
            alignment_y,
            float(np.median(sample_gray)),
        )
        sample_rgb = np.asarray(sample, dtype=np.uint8)
        sample_rgb = _shift_array(
            sample_rgb,
            alignment_x,
            alignment_y,
            float(np.median(sample_rgb)),
        )
        sample = Image.fromarray(sample_rgb, mode="RGB")
    normalized_sample = _normalize_lighting(reference_gray, sample_gray)
    difference = np.abs(reference_gray - normalized_sample)

    diff_image = Image.fromarray(np.uint8(np.clip(difference, 0, 255)), mode="L")
    if config.blur_radius:
        diff_image = diff_image.filter(ImageFilter.GaussianBlur(config.blur_radius))
    difference = np.asarray(diff_image, dtype=np.float32)

    mask_image = Image.fromarray(
        np.uint8(difference >= config.difference_threshold) * 255,
        mode="L",
    )
    if config.morphology_size > 1:
        mask_image = mask_image.filter(ImageFilter.MaxFilter(config.morphology_size))
        mask_image = mask_image.filter(ImageFilter.MinFilter(config.morphology_size))
    mask = np.asarray(mask_image) > 0

    regions = _connected_components(mask, difference, config.minimum_defect_area)
    accepted_mask = np.zeros(mask.shape, dtype=bool)
    for region in regions:
        y2 = region.y + region.height
        x2 = region.x + region.width
        accepted_mask[region.y:y2, region.x:x2] |= mask[region.y:y2, region.x:x2]

    defect_pixels = int(accepted_mask.sum())
    image_pixels = int(mask.size)
    defect_ratio = defect_pixels / image_pixels if image_pixels else 0.0
    verdict = "FAIL" if defect_ratio > config.maximum_defect_ratio else "PASS"
    score = min(100.0, defect_ratio / max(config.maximum_defect_ratio, 1e-9) * 100.0)

    overlay = sample.copy()
    draw = ImageDraw.Draw(overlay, "RGBA")
    for index, region in enumerate(regions, start=1):
        x2 = region.x + region.width - 1
        y2 = region.y + region.height - 1
        draw.rectangle((region.x, region.y, x2, y2), outline=(239, 68, 68, 255), width=3)
        label = f"D{index}: {region.area}px"
        text_box = draw.textbbox((region.x, max(0, region.y - 17)), label)
        draw.rectangle(text_box, fill=(127, 29, 29, 220))
        draw.text((region.x, max(0, region.y - 17)), label, fill="white")

    heat = np.zeros((*difference.shape, 3), dtype=np.uint8)
    scaled = np.uint8(np.clip(difference * 4, 0, 255))
    heat[..., 0] = scaled
    heat[..., 1] = np.uint8(scaled * 0.35)
    difference_visual = Image.fromarray(heat, mode="RGB")

    return InspectionResult(
        verdict=verdict,
        defect_ratio=round(defect_ratio, 6),
        defect_pixels=defect_pixels,
        image_pixels=image_pixels,
        score=round(score, 2),
        regions=regions,
        overlay_png=image_to_png(overlay),
        difference_png=image_to_png(difference_visual),
        config=config,
        alignment_x=alignment_x,
        alignment_y=alignment_y,
    )

