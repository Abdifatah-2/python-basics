from __future__ import annotations

import argparse
import json
from pathlib import Path

from .inspection import InspectionConfig, inspect_part


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect one metal-part image")
    parser.add_argument("--reference", required=True, help="Known-good reference image")
    parser.add_argument("--sample", required=True, help="Part image to inspect")
    parser.add_argument("--output", default="inspection-overlay.png")
    parser.add_argument("--difference-threshold", type=int, default=28)
    parser.add_argument("--minimum-defect-area", type=int, default=24)
    parser.add_argument("--maximum-defect-ratio", type=float, default=0.003)
    parser.add_argument("--maximum-alignment-shift", type=int, default=12)
    args = parser.parse_args()
    config = InspectionConfig(
        difference_threshold=args.difference_threshold,
        minimum_defect_area=args.minimum_defect_area,
        maximum_defect_ratio=args.maximum_defect_ratio,
        maximum_alignment_shift=args.maximum_alignment_shift,
    )
    result = inspect_part(args.reference, args.sample, config)
    Path(args.output).write_bytes(result.overlay_png)
    print(json.dumps(result.to_dict(include_images=False), indent=2))
    raise SystemExit(0 if result.verdict == "PASS" else 2)


if __name__ == "__main__":
    main()

