from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from .inspection import InspectionConfig, image_to_png, load_image


def safe_profile_id(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", value.strip()).strip("-._")
    if not cleaned:
        raise ValueError("profile_id must contain letters or numbers")
    return cleaned[:80]


@dataclass(frozen=True)
class PartProfile:
    profile_id: str
    display_name: str
    reference_png: bytes
    config: InspectionConfig

    def summary(self) -> dict[str, Any]:
        return {
            "profile_id": self.profile_id,
            "display_name": self.display_name,
            "config": asdict(self.config),
        }


class ProfileStore:
    def __init__(self, root: str | Path) -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def save(
        self,
        profile_id: str,
        display_name: str,
        reference: bytes,
        config: InspectionConfig,
    ) -> PartProfile:
        config.validate()
        identifier = safe_profile_id(profile_id)
        name = display_name.strip()[:120] or identifier
        directory = self.root / identifier
        directory.mkdir(parents=True, exist_ok=True)
        reference_png = image_to_png(load_image(reference))
        (directory / "reference.png").write_bytes(reference_png)
        metadata = {"profile_id": identifier, "display_name": name, "config": asdict(config)}
        (directory / "profile.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
        return PartProfile(identifier, name, reference_png, config)

    def get(self, profile_id: str) -> PartProfile:
        identifier = safe_profile_id(profile_id)
        directory = self.root / identifier
        try:
            metadata = json.loads((directory / "profile.json").read_text(encoding="utf-8"))
            reference = (directory / "reference.png").read_bytes()
        except FileNotFoundError as exc:
            raise ValueError(f"Unknown calibration profile: {identifier}") from exc
        return PartProfile(
            profile_id=identifier,
            display_name=str(metadata.get("display_name", identifier)),
            reference_png=reference,
            config=InspectionConfig(**metadata["config"]),
        )

    def list(self) -> list[dict[str, Any]]:
        profiles: list[dict[str, Any]] = []
        for path in sorted(self.root.glob("*/profile.json")):
            try:
                metadata = json.loads(path.read_text(encoding="utf-8"))
                profiles.append(
                    {
                        "profile_id": metadata["profile_id"],
                        "display_name": metadata.get("display_name", metadata["profile_id"]),
                        "config": metadata["config"],
                    }
                )
            except (KeyError, TypeError, json.JSONDecodeError):
                continue
        return profiles

