from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

from app.calibration import calibrate_inspection
from app.inspection import InspectionConfig, inspect_part
from app.profiles import ProfileStore
from app.storage import InspectionStore


def make_reference() -> Image.Image:
    image = Image.new("RGB", (320, 220), (36, 40, 43))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((45, 35, 275, 185), radius=16, fill=(145, 150, 154), outline=(210, 214, 218), width=3)
    draw.ellipse((75, 75, 115, 115), fill=(25, 28, 30))
    draw.ellipse((205, 75, 245, 115), fill=(25, 28, 30))
    return image


class InspectionTests(unittest.TestCase):
    def test_identical_part_passes(self) -> None:
        reference = make_reference()
        result = inspect_part(reference, reference.copy())
        self.assertEqual(result.verdict, "PASS")
        self.assertEqual(result.defect_pixels, 0)

    def test_large_scratch_fails(self) -> None:
        reference = make_reference()
        sample = reference.copy()
        draw = ImageDraw.Draw(sample)
        draw.line((90, 150, 245, 55), fill=(20, 20, 20), width=9)
        result = inspect_part(
            reference,
            sample,
            InspectionConfig(maximum_defect_ratio=0.001),
        )
        self.assertEqual(result.verdict, "FAIL")
        self.assertGreater(len(result.regions), 0)

    def test_small_translation_is_aligned(self) -> None:
        reference = make_reference()
        sample = Image.new("RGB", reference.size, (36, 40, 43))
        sample.paste(reference, (6, -4))
        result = inspect_part(reference, sample)
        self.assertEqual((result.alignment_x, result.alignment_y), (-6, 4))
        self.assertEqual(result.verdict, "PASS")

    def test_store_records_result(self) -> None:
        reference = make_reference()
        result = inspect_part(reference, reference.copy())
        with tempfile.TemporaryDirectory() as temporary_directory:
            store = InspectionStore(Path(temporary_directory) / "inspection.db")
            identifier = store.add("PART-1", "OP-1", result)
            self.assertEqual(identifier, 1)
            recent = store.recent()
            self.assertEqual(recent[0]["part_id"], "PART-1")

    def test_part_profile_round_trip(self) -> None:
        reference = make_reference()
        with tempfile.TemporaryDirectory() as temporary_directory:
            store = ProfileStore(Path(temporary_directory))
            from app.inspection import image_to_png

            saved = store.save("PART-100", "Part 100", image_to_png(reference), InspectionConfig())
            loaded = store.get(saved.profile_id)
            self.assertEqual(loaded.display_name, "Part 100")
            self.assertEqual(loaded.config.maximum_alignment_shift, 12)
            self.assertEqual(len(store.list()), 1)

    def test_calibration_separates_good_and_defective_parts(self) -> None:
        reference = make_reference()
        shifted_good = Image.new("RGB", reference.size, (36, 40, 43))
        shifted_good.paste(reference, (3, -2))
        scratched = reference.copy()
        ImageDraw.Draw(scratched).line((70, 160, 250, 55), fill=(15, 15, 15), width=10)
        missing_hole = reference.copy()
        ImageDraw.Draw(missing_hole).ellipse((205, 75, 245, 115), fill=(145, 150, 154))

        calibration = calibrate_inspection(
            reference,
            [reference.copy(), shifted_good],
            [scratched, missing_hole],
        )
        self.assertEqual(calibration.metrics.false_reject_rate, 0)
        self.assertEqual(calibration.metrics.false_accept_rate, 0)
        self.assertEqual(calibration.metrics.balanced_accuracy, 1)
        self.assertEqual(inspect_part(reference, shifted_good, calibration.config).verdict, "PASS")
        self.assertEqual(inspect_part(reference, scratched, calibration.config).verdict, "FAIL")


if __name__ == "__main__":
    unittest.main()

